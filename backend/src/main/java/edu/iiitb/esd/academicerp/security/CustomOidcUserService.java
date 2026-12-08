package edu.iiitb.esd.academicerp.security;

import edu.iiitb.esd.academicerp.entity.AppUser;
import edu.iiitb.esd.academicerp.entity.Employee;
import edu.iiitb.esd.academicerp.entity.Role;
import edu.iiitb.esd.academicerp.repository.AppUserRepository;
import edu.iiitb.esd.academicerp.repository.EmployeeRepository;
import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.oauth2.client.oidc.userinfo.OidcUserRequest;
import org.springframework.security.oauth2.client.oidc.userinfo.OidcUserService;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

@Service
public class CustomOidcUserService extends OidcUserService {

    private final AppUserRepository appUserRepository;
    private final EmployeeRepository employeeRepository;

    @Value("${app.admin-emails:}")
    private String adminEmailsCsv;

    public CustomOidcUserService(
            AppUserRepository appUserRepository,
            EmployeeRepository employeeRepository) {
        this.appUserRepository = appUserRepository;
        this.employeeRepository = employeeRepository;
    }

    @Override
    @Transactional
    public OidcUser loadUser(OidcUserRequest userRequest) throws OAuth2AuthenticationException {
        OidcUser oidcUser = super.loadUser(userRequest);

        String email = oidcUser.getEmail();
        if (!StringUtils.hasText(email)) {
            Object attr = oidcUser.getAttribute("email");
            email = attr != null ? attr.toString() : null;
        }
        if (!StringUtils.hasText(email)) {
            throw new OAuth2AuthenticationException(
                    new OAuth2Error("invalid_user"),
                    "Google account did not return an email"
            );
        }

        Boolean emailVerified = oidcUser.getEmailVerified();
        if (emailVerified == null) {
            emailVerified = oidcUser.getAttribute("email_verified");
        }
        if (Boolean.FALSE.equals(emailVerified)) {
            throw new OAuth2AuthenticationException(
                    new OAuth2Error("unverified_email"),
                    "Google email is not verified"
            );
        }

        String normalized = email.trim().toLowerCase(Locale.ROOT);
        String name = oidcUser.getFullName();
        if (!StringUtils.hasText(name)) {
            Object attr = oidcUser.getAttribute("name");
            name = attr != null ? attr.toString() : normalized;
        }

        Set<String> adminEmails = parseAdminEmails();
        boolean isAdmin = adminEmails.contains(normalized);
        Optional<Employee> employee = employeeRepository.findByEmailIgnoreCase(normalized);

        // Only ADMIN_EMAILS or seeded faculty employees may enter the app.
        // Student / unknown Google accounts are rejected at login (not later as 403).
        if (!isAdmin && employee.isEmpty()) {
            throw new OAuth2AuthenticationException(
                    new OAuth2Error("unauthorized_user"),
                    "This Google account is not authorized for Academic ERP. "
                            + "Use the Admin or faculty account configured for this project."
            );
        }

        AppUser user = appUserRepository.findByEmailIgnoreCase(normalized).orElseGet(AppUser::new);
        user.setEmail(normalized);
        user.setDisplayName(name);
        user.setRole(isAdmin ? Role.ADMIN : Role.USER);
        employee.ifPresent(user::setEmployee);

        AppUser saved = appUserRepository.save(user);
        Long employeeId = saved.getEmployee() != null ? saved.getEmployee().getEmployeeId() : null;

        return new AppUserPrincipal(
                saved.getId(),
                saved.getEmail(),
                saved.getDisplayName(),
                saved.getRole(),
                employeeId,
                oidcUser
        );
    }

    private Set<String> parseAdminEmails() {
        if (!StringUtils.hasText(adminEmailsCsv)) {
            return Set.of();
        }
        return Arrays.stream(adminEmailsCsv.split(","))
                .map(String::trim)
                .filter(StringUtils::hasText)
                .map(s -> s.toLowerCase(Locale.ROOT))
                .collect(Collectors.toSet());
    }
}
