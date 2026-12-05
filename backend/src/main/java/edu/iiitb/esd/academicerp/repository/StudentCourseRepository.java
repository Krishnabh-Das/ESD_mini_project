package edu.iiitb.esd.academicerp.repository;

import edu.iiitb.esd.academicerp.entity.StudentCourse;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface StudentCourseRepository extends JpaRepository<StudentCourse, Long> {

    List<StudentCourse> findByCourseCourseIdOrderByStudentRollNumberAsc(Long courseId);
}
