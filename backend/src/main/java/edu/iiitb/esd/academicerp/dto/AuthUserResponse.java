package edu.iiitb.esd.academicerp.dto;

import edu.iiitb.esd.academicerp.entity.Role;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class AuthUserResponse {

    private final String email;
    private final String displayName;
    private final Role role;
    private final Long employeeId;
    private final String employeeName;
}
