package edu.iiitb.esd.academicerp.controller;

import edu.iiitb.esd.academicerp.dto.FacultySummaryResponse;
import edu.iiitb.esd.academicerp.dto.FacultyTimetableResponse;
import edu.iiitb.esd.academicerp.security.AppUserPrincipal;
import edu.iiitb.esd.academicerp.service.FacultyTimetableService;
import java.util.List;
import jakarta.validation.constraints.Positive;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/faculty")
@RequiredArgsConstructor
@Validated
public class FacultyController {

    private final FacultyTimetableService facultyTimetableService;

    @GetMapping
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<FacultySummaryResponse>> listFaculty() {
        return ResponseEntity.ok(facultyTimetableService.listFaculty());
    }

    @GetMapping("/me/timetable")
    public ResponseEntity<FacultyTimetableResponse> myTimetable(
            @AuthenticationPrincipal AppUserPrincipal principal) {
        return ResponseEntity.ok(facultyTimetableService.getOwnTimetable(principal));
    }

    @GetMapping("/{employeeId}/timetable")
    public ResponseEntity<FacultyTimetableResponse> facultyTimetable(
            @PathVariable @Positive Long employeeId,
            @AuthenticationPrincipal AppUserPrincipal principal) {
        return ResponseEntity.ok(facultyTimetableService.getTimetableForFaculty(employeeId, principal));
    }
}
