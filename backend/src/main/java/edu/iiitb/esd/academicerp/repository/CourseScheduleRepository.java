package edu.iiitb.esd.academicerp.repository;

import edu.iiitb.esd.academicerp.entity.CourseSchedule;
import java.util.Collection;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface CourseScheduleRepository extends JpaRepository<CourseSchedule, Long> {

    List<CourseSchedule> findByCourseCourseIdIn(Collection<Long> courseIds);
}
