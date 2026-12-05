package edu.iiitb.esd.academicerp.security;

import edu.iiitb.esd.academicerp.entity.Role;
import java.io.Serializable;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.core.oidc.OidcIdToken;
import org.springframework.security.oauth2.core.oidc.OidcUserInfo;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;

@Getter
public class AppUserPrincipal implements OidcUser, Serializable {

    private static final long serialVersionUID = 1L;

    private final Long userId;
    private final String email;
    private final String displayName;
    private final Role role;
    private final Long employeeId;
    private final OidcUser oidcUser;

    public AppUserPrincipal(
            Long userId,
            String email,
            String displayName,
            Role role,
            Long employeeId,
            OidcUser oidcUser) {
        this.userId = userId;
        this.email = email;
        this.displayName = displayName;
        this.role = role;
        this.employeeId = employeeId;
        this.oidcUser = oidcUser;
    }

    public boolean isAdmin() {
        return role == Role.ADMIN;
    }

    @Override
    public Map<String, Object> getAttributes() {
        return oidcUser.getAttributes();
    }

    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority("ROLE_" + role.name()));
    }

    @Override
    public String getName() {
        return email;
    }

    @Override
    public Map<String, Object> getClaims() {
        return oidcUser.getClaims();
    }

    @Override
    public OidcUserInfo getUserInfo() {
        return oidcUser.getUserInfo();
    }

    @Override
    public OidcIdToken getIdToken() {
        return oidcUser.getIdToken();
    }
}
