package edu.iiitb.esd.academicerp.dto;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class FacultySummaryResponse {

    private final Long employeeId;
    private final String firstName;
    private final String lastName;
    private final String email;
    private final String title;
    private final String departmentName;
}
