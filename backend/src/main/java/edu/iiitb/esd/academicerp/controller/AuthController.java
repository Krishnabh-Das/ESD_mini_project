package edu.iiitb.esd.academicerp.controller;

import edu.iiitb.esd.academicerp.dto.AuthUserResponse;
import edu.iiitb.esd.academicerp.exception.UnauthorizedAccessException;
import edu.iiitb.esd.academicerp.security.AppUserPrincipal;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @GetMapping("/me")
    public ResponseEntity<AuthUserResponse> me(Authentication authentication) {
        AppUserPrincipal principal = extractPrincipal(authentication);

        return ResponseEntity.ok(
                AuthUserResponse.builder()
                        .email(principal.getEmail())
                        .displayName(principal.getDisplayName())
                        .role(principal.getRole())
                        .employeeId(principal.getEmployeeId())
                        .employeeName(principal.getDisplayName())
                        .build()
        );
    }

    private AppUserPrincipal extractPrincipal(Authentication authentication) {
        if (authentication == null || !authentication.isAuthenticated()) {
            throw new UnauthorizedAccessException("Not logged in");
        }
        Object principal = authentication.getPrincipal();
        if (principal instanceof AppUserPrincipal appUser) {
            return appUser;
        }
        throw new UnauthorizedAccessException("Not logged in");
    }
}
