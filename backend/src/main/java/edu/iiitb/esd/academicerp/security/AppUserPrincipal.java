package edu.iiitb.esd.academicerp.security;

import edu.iiitb.esd.academicerp.entity.Role;
import java.io.Serializable;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.core.user.OAuth2User;

@Getter
public class AppUserPrincipal implements OAuth2User, Serializable {

    private static final long serialVersionUID = 1L;

    private final Long userId;
    private final String email;
    private final String displayName;
    private final Role role;
    private final Long employeeId;
    private final Map<String, Object> attributes;

    public AppUserPrincipal(
            Long userId,
            String email,
            String displayName,
            Role role,
            Long employeeId,
            Map<String, Object> attributes) {
        this.userId = userId;
        this.email = email;
        this.displayName = displayName;
        this.role = role;
        this.employeeId = employeeId;
        this.attributes = attributes;
    }

    public boolean isAdmin() {
        return role == Role.ADMIN;
    }

    @Override
    public Map<String, Object> getAttributes() {
        return attributes;
    }

    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority("ROLE_" + role.name()));
    }

    @Override
    public String getName() {
        return email;
    }
}
