package edu.iiitb.esd.academicerp.dto;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class StudentSummaryResponse {

    private final Long studentId;
    private final String rollNumber;
    private final String firstName;
    private final String lastName;
    private final String email;
    private final Double cgpa;
}
