package edu.iiitb.esd.academicerp.controller;

import edu.iiitb.esd.academicerp.dto.CourseStudentsResponse;
import edu.iiitb.esd.academicerp.security.AppUserPrincipal;
import edu.iiitb.esd.academicerp.service.FacultyTimetableService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/courses")
@RequiredArgsConstructor
public class CourseController {

    private final FacultyTimetableService facultyTimetableService;

    @GetMapping("/{courseId}/students")
    public ResponseEntity<CourseStudentsResponse> enrolledStudents(
            @PathVariable Long courseId,
            @AuthenticationPrincipal AppUserPrincipal principal) {
        return ResponseEntity.ok(facultyTimetableService.getCourseStudents(courseId, principal));
    }
}
