package edu.iiitb.esd.academicerp.service;

import edu.iiitb.esd.academicerp.dto.CourseStudentsResponse;
import edu.iiitb.esd.academicerp.dto.FacultySummaryResponse;
import edu.iiitb.esd.academicerp.dto.FacultyTimetableResponse;
import edu.iiitb.esd.academicerp.dto.StudentSummaryResponse;
import edu.iiitb.esd.academicerp.dto.TimetableSlotResponse;
import edu.iiitb.esd.academicerp.entity.Course;
import edu.iiitb.esd.academicerp.entity.CourseSchedule;
import edu.iiitb.esd.academicerp.entity.Employee;
import edu.iiitb.esd.academicerp.entity.FacultyCourse;
import edu.iiitb.esd.academicerp.entity.SpecialisationCourse;
import edu.iiitb.esd.academicerp.entity.StudentCourse;
import edu.iiitb.esd.academicerp.exception.ForbiddenOperationException;
import edu.iiitb.esd.academicerp.exception.ResourceNotFoundException;
import edu.iiitb.esd.academicerp.repository.CourseRepository;
import edu.iiitb.esd.academicerp.repository.CourseScheduleRepository;
import edu.iiitb.esd.academicerp.repository.EmployeeRepository;
import edu.iiitb.esd.academicerp.repository.FacultyCourseRepository;
import edu.iiitb.esd.academicerp.repository.SpecialisationCourseRepository;
import edu.iiitb.esd.academicerp.repository.StudentCourseRepository;
import edu.iiitb.esd.academicerp.security.AppUserPrincipal;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class FacultyTimetableService {

    private static final List<String> DAY_ORDER = List.of(
            "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    );

    private final EmployeeRepository employeeRepository;
    private final FacultyCourseRepository facultyCourseRepository;
    private final CourseScheduleRepository courseScheduleRepository;
    private final SpecialisationCourseRepository specialisationCourseRepository;
    private final StudentCourseRepository studentCourseRepository;
    private final CourseRepository courseRepository;

    @Transactional(readOnly = true)
    public List<FacultySummaryResponse> listFaculty() {
        return facultyCourseRepository.findAll().stream()
                .map(FacultyCourse::getFaculty)
                .collect(Collectors.toMap(Employee::getEmployeeId, e -> e, (a, b) -> a))
                .values()
                .stream()
                .sorted(Comparator.comparing(Employee::getLastName).thenComparing(Employee::getFirstName))
                .map(this::toFacultySummary)
                .toList();
    }

    @Transactional(readOnly = true)
    public FacultyTimetableResponse getOwnTimetable(AppUserPrincipal principal) {
        Long employeeId = requireLinkedFaculty(principal);
        return buildTimetable(employeeId);
    }

    @Transactional(readOnly = true)
    public FacultyTimetableResponse getTimetableForFaculty(Long employeeId, AppUserPrincipal principal) {
        if (principal.isAdmin()) {
            return buildTimetable(employeeId);
        }
        Long ownId = requireLinkedFaculty(principal);
        if (!ownId.equals(employeeId)) {
            throw new ForbiddenOperationException("Faculty can only view their own timetable");
        }
        return buildTimetable(employeeId);
    }

    @Transactional(readOnly = true)
    public CourseStudentsResponse getCourseStudents(Long courseId, AppUserPrincipal principal) {
        Course course = courseRepository.findById(courseId)
                .orElseThrow(() -> new ResourceNotFoundException("Course not found: " + courseId));

        if (!principal.isAdmin()) {
            Long employeeId = requireLinkedFaculty(principal);
            boolean teaches = facultyCourseRepository.existsByFacultyEmployeeIdAndCourseCourseId(employeeId, courseId);
            if (!teaches) {
                throw new ForbiddenOperationException("You can only view students for courses you teach");
            }
        }

        List<StudentSummaryResponse> students = studentCourseRepository
                .findByCourseCourseIdOrderByStudentRollNumberAsc(courseId)
                .stream()
                .map(StudentCourse::getStudent)
                .map(s -> StudentSummaryResponse.builder()
                        .studentId(s.getStudentId())
                        .rollNumber(s.getRollNumber())
                        .firstName(s.getFirstName())
                        .lastName(s.getLastName())
                        .email(s.getEmail())
                        .cgpa(s.getCgpa())
                        .build())
                .toList();

        return CourseStudentsResponse.builder()
                .courseId(course.getCourseId())
                .courseCode(course.getCourseCode())
                .courseName(course.getName())
                .capacity(course.getCapacity())
                .students(students)
                .build();
    }

    private FacultyTimetableResponse buildTimetable(Long employeeId) {
        Employee faculty = employeeRepository.findById(employeeId)
                .orElseThrow(() -> new ResourceNotFoundException("Faculty not found: " + employeeId));

        List<FacultyCourse> links = facultyCourseRepository.findByFacultyEmployeeId(employeeId);
        List<Long> courseIds = links.stream()
                .map(fc -> fc.getCourse().getCourseId())
                .toList();

        Map<Long, List<String[]>> specialisationsByCourse = new LinkedHashMap<>();
        if (!courseIds.isEmpty()) {
            for (SpecialisationCourse sc : specialisationCourseRepository.findByCourseCourseIdIn(courseIds)) {
                specialisationsByCourse
                        .computeIfAbsent(sc.getCourse().getCourseId(), id -> new ArrayList<>())
                        .add(new String[]{sc.getSpecialisation().getCode(), sc.getSpecialisation().getName()});
            }
        }

        List<CourseSchedule> schedules = courseIds.isEmpty()
                ? List.of()
                : courseScheduleRepository.findByCourseCourseIdIn(courseIds);

        List<TimetableSlotResponse> slots = schedules.stream()
                .map(sch -> {
                    Course c = sch.getCourse();
                    List<String[]> specs = specialisationsByCourse.getOrDefault(c.getCourseId(), List.of());
                    String specCodes = specs.stream().map(s -> s[0]).filter(v -> v != null && !v.isBlank())
                            .collect(Collectors.joining(", "));
                    String specNames = specs.stream().map(s -> s[1]).filter(v -> v != null && !v.isBlank())
                            .collect(Collectors.joining(", "));
                    return TimetableSlotResponse.builder()
                            .scheduleId(sch.getId())
                            .courseId(c.getCourseId())
                            .courseCode(c.getCourseCode())
                            .courseName(c.getName())
                            .credits(c.getCredits())
                            .day(sch.getDayOfWeek())
                            .time(sch.getTimeSlot())
                            .room(sch.getRoom())
                            .building(sch.getBuilding())
                            .specialisationCode(specCodes.isEmpty() ? null : specCodes)
                            .specialisationName(specNames.isEmpty() ? null : specNames)
                            .build();
                })
                .sorted(Comparator
                        .comparing((TimetableSlotResponse s) -> dayIndex(s.getDay()))
                        .thenComparing(TimetableSlotResponse::getTime)
                        .thenComparing(TimetableSlotResponse::getCourseCode))
                .collect(Collectors.toList());

        return FacultyTimetableResponse.builder()
                .employeeId(faculty.getEmployeeId())
                .facultyName(faculty.getFirstName() + " " + faculty.getLastName())
                .email(faculty.getEmail())
                .slots(slots)
                .build();
    }

    private int dayIndex(String day) {
        int idx = DAY_ORDER.indexOf(day);
        return idx >= 0 ? idx : 99;
    }

    private Long requireLinkedFaculty(AppUserPrincipal principal) {
        if (principal.getEmployeeId() == null) {
            throw new ForbiddenOperationException("No faculty profile is linked to this account");
        }
        return principal.getEmployeeId();
    }

    private FacultySummaryResponse toFacultySummary(Employee e) {
        return FacultySummaryResponse.builder()
                .employeeId(e.getEmployeeId())
                .firstName(e.getFirstName())
                .lastName(e.getLastName())
                .email(e.getEmail())
                .title(e.getTitle())
                .departmentName(e.getDepartment() != null ? e.getDepartment().getName() : null)
                .build();
    }
}
