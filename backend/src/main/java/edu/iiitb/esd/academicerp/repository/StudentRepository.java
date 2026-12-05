package edu.iiitb.esd.academicerp.repository;

import edu.iiitb.esd.academicerp.entity.Student;
import org.springframework.data.jpa.repository.JpaRepository;

public interface StudentRepository extends JpaRepository<Student, Long> {
}
