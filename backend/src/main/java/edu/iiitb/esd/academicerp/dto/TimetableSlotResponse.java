package edu.iiitb.esd.academicerp.dto;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class TimetableSlotResponse {

    private final Long scheduleId;
    private final Long courseId;
    private final String courseCode;
    private final String courseName;
    private final Integer credits;
    private final String day;
    private final String time;
    private final String room;
    private final String building;
    private final String specialisationCode;
    private final String specialisationName;
}
