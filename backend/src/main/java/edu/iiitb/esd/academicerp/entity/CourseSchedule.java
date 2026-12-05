package edu.iiitb.esd.academicerp.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "course_schedule")
@Getter
@Setter
@NoArgsConstructor
public class CourseSchedule {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "course_id", nullable = false)
    private Course course;

    /** e.g. 09:00-10:30 */
    @Column(name = "time_slot", nullable = false, length = 20)
    private String timeSlot;

    /** e.g. Monday */
    @Column(name = "day_of_week", nullable = false, length = 20)
    private String dayOfWeek;

    @Column(length = 30)
    private String room;

    @Column(length = 50)
    private String building;
}
