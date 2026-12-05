package edu.iiitb.esd.academicerp.repository;

import edu.iiitb.esd.academicerp.entity.SpecialisationCourse;
import java.util.Collection;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface SpecialisationCourseRepository extends JpaRepository<SpecialisationCourse, Long> {

    List<SpecialisationCourse> findByCourseCourseIdIn(Collection<Long> courseIds);
}
