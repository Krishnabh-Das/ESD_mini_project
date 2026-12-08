package edu.iiitb.esd.academicerp.config;

import edu.iiitb.esd.academicerp.entity.AppUser;
import edu.iiitb.esd.academicerp.entity.Course;
import edu.iiitb.esd.academicerp.entity.CourseSchedule;
import edu.iiitb.esd.academicerp.entity.Department;
import edu.iiitb.esd.academicerp.entity.Employee;
import edu.iiitb.esd.academicerp.entity.FacultyCourse;
import edu.iiitb.esd.academicerp.entity.Role;
import edu.iiitb.esd.academicerp.entity.Specialisation;
import edu.iiitb.esd.academicerp.entity.SpecialisationCourse;
import edu.iiitb.esd.academicerp.entity.Student;
import edu.iiitb.esd.academicerp.entity.StudentCourse;
import edu.iiitb.esd.academicerp.repository.AppUserRepository;
import edu.iiitb.esd.academicerp.repository.CourseRepository;
import edu.iiitb.esd.academicerp.repository.CourseScheduleRepository;
import edu.iiitb.esd.academicerp.repository.DepartmentRepository;
import edu.iiitb.esd.academicerp.repository.EmployeeRepository;
import edu.iiitb.esd.academicerp.repository.FacultyCourseRepository;
import edu.iiitb.esd.academicerp.repository.SpecialisationCourseRepository;
import edu.iiitb.esd.academicerp.repository.SpecialisationRepository;
import edu.iiitb.esd.academicerp.repository.StudentCourseRepository;
import edu.iiitb.esd.academicerp.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
@RequiredArgsConstructor
public class SeedData implements CommandLineRunner {

    private final DepartmentRepository departmentRepository;
    private final EmployeeRepository employeeRepository;
    private final SpecialisationRepository specialisationRepository;
    private final CourseRepository courseRepository;
    private final FacultyCourseRepository facultyCourseRepository;
    private final CourseScheduleRepository courseScheduleRepository;
    private final SpecialisationCourseRepository specialisationCourseRepository;
    private final StudentRepository studentRepository;
    private final StudentCourseRepository studentCourseRepository;
    private final AppUserRepository appUserRepository;

    @Override
    @Transactional
    public void run(String... args) {
        if (courseRepository.count() > 0) {
            return;
        }

        Department cse = dept("Computer Science", 40);
        Department adminDept = dept("Administration", 10);

        // Real Google accounts used for demo OAuth (Admin + Normal User faculty).
        Employee priya = employee("Priya", "Sharma", "krishnabhdas6@gmail.com", "Assistant Professor", cse);
        Employee arjun = employee("Arjun", "Mehta", "jalehump56@gmail.com", "Associate Professor", cse);
        Employee adminEmp = employee("Admin", "User", "krishnabhdas3@gmail.com", "ERP Admin", adminDept);

        Specialisation ts = spec("TS", "Theory & Systems", "Core systems track", 2024, 20);
        Specialisation ds = spec("DS", "Data Science", "ML and data track", 2024, 20);

        Course c1 = course("CS601", "Distributed Systems", "Consistency and replication", 2024, "Monsoon", 4, 40);
        Course c2 = course("CS602", "Machine Learning", "Supervised learning basics", 2024, "Monsoon", 4, 40);
        Course c3 = course("CS603", "Database Systems", "Query processing and storage", 2024, "Monsoon", 4, 35);
        Course c4 = course("CS604", "Computer Networks", "Routing and transport", 2024, "Monsoon", 3, 40);

        linkFaculty(priya, c1);
        linkFaculty(priya, c3);
        linkFaculty(arjun, c2);
        linkFaculty(arjun, c4);

        schedule(c1, "09:00-10:30", "Monday", "R101", "Academic Block");
        schedule(c1, "09:00-10:30", "Wednesday", "R101", "Academic Block");
        schedule(c2, "11:00-12:30", "Tuesday", "R202", "Academic Block");
        schedule(c2, "11:00-12:30", "Thursday", "R202", "Academic Block");
        schedule(c3, "14:00-15:30", "Monday", "R105", "Academic Block");
        schedule(c3, "14:00-15:30", "Friday", "R105", "Academic Block");
        schedule(c4, "09:00-10:30", "Tuesday", "R110", "Academic Block");
        schedule(c4, "09:00-10:30", "Thursday", "R110", "Academic Block");

        linkSpec(ts, c1);
        linkSpec(ts, c3);
        linkSpec(ts, c4);
        linkSpec(ds, c2);
        linkSpec(ds, c3);

        Student s1 = student("MT2026001", "Asha", "Rao", "asha.rao@example.com", 3.6, 16, 2026);
        Student s2 = student("MT2026002", "Vikram", "Singh", "vikram.s@example.com", 3.2, 16, 2026);
        Student s3 = student("MT2026003", "Neha", "Patel", "neha.p@example.com", 3.8, 20, 2026);
        Student s4 = student("MT2026004", "Rohan", "Das", "rohan.d@example.com", 3.1, 12, 2026);
        Student s5 = student("MT2026005", "Isha", "Nair", "isha.n@example.com", 3.5, 16, 2026);

        enroll(s1, c1); enroll(s2, c1); enroll(s3, c1); enroll(s5, c1);
        enroll(s1, c2); enroll(s3, c2); enroll(s4, c2);
        enroll(s2, c3); enroll(s3, c3); enroll(s4, c3); enroll(s5, c3);
        enroll(s1, c4); enroll(s2, c4); enroll(s5, c4);

        appUser("krishnabhdas3@gmail.com", Role.ADMIN, "Admin User", adminEmp);
        appUser("krishnabhdas6@gmail.com", Role.USER, "Priya Sharma", priya);
        appUser("jalehump56@gmail.com", Role.USER, "Arjun Mehta", arjun);
    }

    private Department dept(String name, int capacity) {
        Department d = new Department();
        d.setName(name);
        d.setCapacity(capacity);
        return departmentRepository.save(d);
    }

    private Employee employee(String first, String last, String email, String title, Department dept) {
        Employee e = new Employee();
        e.setFirstName(first);
        e.setLastName(last);
        e.setEmail(email);
        e.setTitle(title);
        e.setPhotographPath("/photos/" + email.split("@")[0] + ".jpg");
        e.setDepartment(dept);
        return employeeRepository.save(e);
    }

    private Specialisation spec(String code, String name, String desc, int year, int credits) {
        Specialisation s = new Specialisation();
        s.setCode(code);
        s.setName(name);
        s.setDescription(desc);
        s.setAcademicYear(year);
        s.setCreditsRequired(credits);
        return specialisationRepository.save(s);
    }

    private Course course(String code, String name, String desc, int year, String term, int credits, int capacity) {
        Course c = new Course();
        c.setCourseCode(code);
        c.setName(name);
        c.setDescription(desc);
        c.setAcademicYear(year);
        c.setTerm(term);
        c.setCredits(credits);
        c.setCapacity(capacity);
        return courseRepository.save(c);
    }

    private void linkFaculty(Employee faculty, Course course) {
        FacultyCourse fc = new FacultyCourse();
        fc.setFaculty(faculty);
        fc.setCourse(course);
        facultyCourseRepository.save(fc);
    }

    private void schedule(Course course, String time, String day, String room, String building) {
        CourseSchedule s = new CourseSchedule();
        s.setCourse(course);
        s.setTimeSlot(time);
        s.setDayOfWeek(day);
        s.setRoom(room);
        s.setBuilding(building);
        courseScheduleRepository.save(s);
    }

    private void linkSpec(Specialisation spec, Course course) {
        SpecialisationCourse sc = new SpecialisationCourse();
        sc.setSpecialisation(spec);
        sc.setCourse(course);
        specialisationCourseRepository.save(sc);
    }

    private Student student(
            String roll, String first, String last, String email, double cgpa, int credits, int year) {
        Student s = new Student();
        s.setRollNumber(roll);
        s.setFirstName(first);
        s.setLastName(last);
        s.setEmail(email);
        s.setCgpa(cgpa);
        s.setTotalCredits(credits);
        s.setGraduationYear(year);
        return studentRepository.save(s);
    }

    private void enroll(Student student, Course course) {
        StudentCourse sc = new StudentCourse();
        sc.setStudent(student);
        sc.setCourse(course);
        studentCourseRepository.save(sc);
    }

    private void appUser(String email, Role role, String displayName, Employee employee) {
        AppUser u = new AppUser();
        u.setEmail(email);
        u.setRole(role);
        u.setDisplayName(displayName);
        u.setEmployee(employee);
        appUserRepository.save(u);
    }
}
