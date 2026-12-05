package edu.iiitb.esd.academicerp.controller;

import edu.iiitb.esd.academicerp.dto.AuthUserResponse;
import edu.iiitb.esd.academicerp.exception.UnauthorizedAccessException;
import edu.iiitb.esd.academicerp.security.AppUserPrincipal;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @GetMapping("/me")
    public ResponseEntity<AuthUserResponse> me(@AuthenticationPrincipal AppUserPrincipal principal) {
        if (principal == null) {
            throw new UnauthorizedAccessException("Not logged in");
        }

        String employeeName = null;
        if (principal.getEmployeeId() != null && principal.getDisplayName() != null) {
            employeeName = principal.getDisplayName();
        }

        return ResponseEntity.ok(
                AuthUserResponse.builder()
                        .email(principal.getEmail())
                        .displayName(principal.getDisplayName())
                        .role(principal.getRole())
                        .employeeId(principal.getEmployeeId())
                        .employeeName(employeeName)
                        .build()
        );
    }
}
