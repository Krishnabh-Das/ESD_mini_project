package edu.iiitb.esd.academicerp.repository;

import edu.iiitb.esd.academicerp.entity.Department;
import org.springframework.data.jpa.repository.JpaRepository;

public interface DepartmentRepository extends JpaRepository<Department, Long> {
}
