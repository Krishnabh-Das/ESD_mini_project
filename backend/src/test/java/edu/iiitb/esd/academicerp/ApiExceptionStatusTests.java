package edu.iiitb.esd.academicerp;

import static org.mockito.Mockito.mock;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import edu.iiitb.esd.academicerp.entity.Role;
import edu.iiitb.esd.academicerp.security.AppUserPrincipal;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

@SpringBootTest
@AutoConfigureMockMvc
@TestPropertySource(properties = {
        "spring.datasource.url=jdbc:h2:mem:exceptiondb;DB_CLOSE_DELAY=-1;MODE=MySQL;DATABASE_TO_LOWER=TRUE",
        "spring.jpa.hibernate.ddl-auto=create-drop",
        "spring.security.oauth2.client.registration.google.client-id=test",
        "spring.security.oauth2.client.registration.google.client-secret=test"
})
class ApiExceptionStatusTests {

    @Autowired
    private MockMvc mockMvc;

    @Test
    void unauthenticatedApiReturns401() throws Exception {
        mockMvc.perform(get("/api/auth/me")).andExpect(status().isUnauthorized());
    }

    @Test
    void unknownApiPathReturns404() throws Exception {
        mockMvc.perform(get("/api/no-such").with(admin())).andExpect(status().isNotFound());
    }

    @Test
    void invalidPathIdReturns400() throws Exception {
        mockMvc.perform(get("/api/faculty/abc/timetable").with(admin())).andExpect(status().isBadRequest());
        mockMvc.perform(get("/api/courses/0/students").with(admin())).andExpect(status().isBadRequest());
    }

    @Test
    void unsupportedMethodReturns405() throws Exception {
        mockMvc.perform(post("/api/auth/me").with(admin())).andExpect(status().isMethodNotAllowed());
    }

    @Test
    void missingFacultyReturns404() throws Exception {
        mockMvc.perform(get("/api/faculty/9999/timetable").with(admin())).andExpect(status().isNotFound());
    }

    @Test
    void facultyCannotOpenAnotherTimetable() throws Exception {
        mockMvc.perform(get("/api/faculty/2/timetable").with(faculty())).andExpect(status().isForbidden());
    }

    private RequestPostProcessor admin() {
        return authentication(token(principal("admin@example.com", Role.ADMIN, 3L)));
    }

    private RequestPostProcessor faculty() {
        return authentication(token(principal("faculty1@example.com", Role.USER, 1L)));
    }

    private UsernamePasswordAuthenticationToken token(AppUserPrincipal principal) {
        return new UsernamePasswordAuthenticationToken(principal, "n/a", principal.getAuthorities());
    }

    private AppUserPrincipal principal(String email, Role role, Long employeeId) {
        return new AppUserPrincipal(1L, email, email, role, employeeId, mock(OidcUser.class));
    }
}
