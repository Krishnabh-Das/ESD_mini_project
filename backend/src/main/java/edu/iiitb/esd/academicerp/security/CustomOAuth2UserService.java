package edu.iiitb.esd.academicerp.security;

import edu.iiitb.esd.academicerp.entity.AppUser;
import edu.iiitb.esd.academicerp.entity.Employee;
import edu.iiitb.esd.academicerp.entity.Role;
import edu.iiitb.esd.academicerp.repository.AppUserRepository;
import edu.iiitb.esd.academicerp.repository.EmployeeRepository;
import java.util.Arrays;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.oauth2.client.userinfo.DefaultOAuth2UserService;
import org.springframework.security.oauth2.client.userinfo.OAuth2UserRequest;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.user.OAuth2User;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

@Service
@RequiredArgsConstructor
public class CustomOAuth2UserService extends DefaultOAuth2UserService {

    private final AppUserRepository appUserRepository;
    private final EmployeeRepository employeeRepository;

    @Value("${app.admin-emails:}")
    private String adminEmailsCsv;

    @Override
    @Transactional
    public OAuth2User loadUser(OAuth2UserRequest userRequest) throws OAuth2AuthenticationException {
        OAuth2User oauthUser = super.loadUser(userRequest);

        String email = oauthUser.getAttribute("email");
        if (!StringUtils.hasText(email)) {
            throw new OAuth2AuthenticationException(
                    new OAuth2Error("invalid_user"),
                    "Google account did not return an email"
            );
        }

        Boolean emailVerified = oauthUser.getAttribute("email_verified");
        if (Boolean.FALSE.equals(emailVerified)) {
            throw new OAuth2AuthenticationException(
                    new OAuth2Error("unverified_email"),
                    "Google email is not verified"
            );
        }

        String normalized = email.trim().toLowerCase(Locale.ROOT);
        String name = oauthUser.getAttribute("name");
        Set<String> adminEmails = parseAdminEmails();

        AppUser user = appUserRepository.findByEmailIgnoreCase(normalized).orElseGet(AppUser::new);
        user.setEmail(normalized);
        user.setDisplayName(StringUtils.hasText(name) ? name : normalized);

        if (adminEmails.contains(normalized)) {
            user.setRole(Role.ADMIN);
        } else {
            user.setRole(Role.USER);
            Employee employee = employeeRepository.findByEmailIgnoreCase(normalized).orElse(null);
            user.setEmployee(employee);
        }

        // Keep linked employee for admins if they also exist as employee rows
        if (user.getEmployee() == null) {
            employeeRepository.findByEmailIgnoreCase(normalized).ifPresent(user::setEmployee);
        }

        AppUser saved = appUserRepository.save(user);
        Long employeeId = saved.getEmployee() != null ? saved.getEmployee().getEmployeeId() : null;

        return new AppUserPrincipal(
                saved.getId(),
                saved.getEmail(),
                saved.getDisplayName(),
                saved.getRole(),
                employeeId,
                oauthUser.getAttributes()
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
