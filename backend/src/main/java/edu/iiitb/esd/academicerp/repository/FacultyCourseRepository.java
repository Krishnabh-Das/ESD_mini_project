package edu.iiitb.esd.academicerp.repository;

import edu.iiitb.esd.academicerp.entity.FacultyCourse;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface FacultyCourseRepository extends JpaRepository<FacultyCourse, Long> {

    List<FacultyCourse> findByFacultyEmployeeId(Long employeeId);

    boolean existsByFacultyEmployeeIdAndCourseCourseId(Long employeeId, Long courseId);
}
