package edu.iiitb.esd.academicerp.dto;

import java.util.List;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class CourseStudentsResponse {

    private final Long courseId;
    private final String courseCode;
    private final String courseName;
    private final Integer capacity;
    private final List<StudentSummaryResponse> students;
}
