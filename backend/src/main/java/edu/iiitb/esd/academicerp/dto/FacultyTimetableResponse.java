package edu.iiitb.esd.academicerp.dto;

import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class FacultyTimetableResponse {

    private final Long employeeId;
    private final String facultyName;
    private final String email;
    private final List<TimetableSlotResponse> slots;
}
