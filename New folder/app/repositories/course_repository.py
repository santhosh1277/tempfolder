from flask import current_app
from .db import get_driver


def create_course(course_data):
    """Create a single course in Neo4j"""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')
    try:
        with driver.session(database=db) as session:
            result = session.run(
                """
                CREATE (c:Course {
                    courseId: $courseId,
                    courseTitle: $courseTitle,
                    code: $code,
                    college: $college,
                    level: $level,
                    pointsCurrent: $pointsCurrent,
                    pointsPrevious: $pointsPrevious,
                    years: $years,
                    courseCategory: $courseCategory,
                    courseCopy: $courseCopy,
                    collegeMore: $collegeMore,
                    province: $province,
                    county: $county,
                    sector1: $sector1,
                    sector2: $sector2,
                    sector3: $sector3,
                    sector4: $sector4,
                    careerInterests1: $careerInterests1,
                    careerInterests2: $careerInterests2,
                    careerInterests3: $careerInterests3,
                    qqi1: $qqi1,
                    irishSkills: $irishSkills,
                    fetac1: $fetac1,
                    noMaths: $noMaths,
                    fMaths: $fMaths,
                    hMaths: $hMaths,
                    science: $science,
                    language: $language,
                    searchString: $searchString,
                    pointsCopy: $pointsCopy,
                    courseSummary: $courseSummary,
                    tags: $tags,
                    sym1: $sym1,
                    sym2: $sym2
                }) RETURN c
                """,
                **course_data
            )
            return result.single()
    except Exception:
        with driver.session() as session:
            result = session.run(
                """
                CREATE (c:Course {
                    courseId: $courseId,
                    courseTitle: $courseTitle,
                    code: $code,
                    college: $college,
                    level: $level,
                    pointsCurrent: $pointsCurrent,
                    pointsPrevious: $pointsPrevious,
                    years: $years,
                    courseCategory: $courseCategory,
                    courseCopy: $courseCopy,
                    collegeMore: $collegeMore,
                    province: $province,
                    county: $county,
                    sector1: $sector1,
                    sector2: $sector2,
                    sector3: $sector3,
                    sector4: $sector4,
                    careerInterests1: $careerInterests1,
                    careerInterests2: $careerInterests2,
                    careerInterests3: $careerInterests3,
                    qqi1: $qqi1,
                    irishSkills: $irishSkills,
                    fetac1: $fetac1,
                    noMaths: $noMaths,
                    fMaths: $fMaths,
                    hMaths: $hMaths,
                    science: $science,
                    language: $language,
                    searchString: $searchString,
                    pointsCopy: $pointsCopy,
                    courseSummary: $courseSummary,
                    tags: $tags,
                    sym1: $sym1,
                    sym2: $sym2
                }) RETURN c
                """,
                **course_data
            )
            return result.single()


def bulk_create_courses(courses_list):
    """Bulk create courses in batches for better performance"""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')
    batch_size = 500
    total = len(courses_list)
    created = 0

    try:
        with driver.session(database=db) as session:
            for i in range(0, total, batch_size):
                batch = courses_list[i:i + batch_size]
                session.run(
                    """
                    UNWIND $courses AS course
                    CREATE (c:Course {
                        courseId: course.courseId,
                        courseTitle: course.courseTitle,
                        code: course.code,
                        college: course.college,
                        level: course.level,
                        pointsCurrent: course.pointsCurrent,
                        pointsPrevious: course.pointsPrevious,
                        years: course.years,
                        courseCategory: course.courseCategory,
                        courseCopy: course.courseCopy,
                        collegeMore: course.collegeMore,
                        province: course.province,
                        county: course.county,
                        sector1: course.sector1,
                        sector2: course.sector2,
                        sector3: course.sector3,
                        sector4: course.sector4,
                        careerInterests1: course.careerInterests1,
                        careerInterests2: course.careerInterests2,
                        careerInterests3: course.careerInterests3,
                        qqi1: course.qqi1,
                        irishSkills: course.irishSkills,
                        fetac1: course.fetac1,
                        noMaths: course.noMaths,
                        fMaths: course.fMaths,
                        hMaths: course.hMaths,
                        science: course.science,
                        language: course.language,
                        searchString: course.searchString,
                        pointsCopy: course.pointsCopy,
                        courseSummary: course.courseSummary,
                        tags: course.tags,
                        sym1: course.sym1,
                        sym2: course.sym2
                    })
                    """,
                    courses=batch
                )
                created += len(batch)
                print(f"Created {created}/{total} courses...")
    except Exception:
        # Fallback to default database
        with driver.session() as session:
            for i in range(0, total, batch_size):
                batch = courses_list[i:i + batch_size]
                session.run(
                    """
                    UNWIND $courses AS course
                    CREATE (c:Course {
                        courseId: course.courseId,
                        courseTitle: course.courseTitle,
                        code: course.code,
                        college: course.college,
                        level: course.level,
                        pointsCurrent: course.pointsCurrent,
                        pointsPrevious: course.pointsPrevious,
                        years: course.years,
                        courseCategory: course.courseCategory,
                        courseCopy: course.courseCopy,
                        collegeMore: course.collegeMore,
                        province: course.province,
                        county: course.county,
                        sector1: course.sector1,
                        sector2: course.sector2,
                        sector3: course.sector3,
                        sector4: course.sector4,
                        careerInterests1: course.careerInterests1,
                        careerInterests2: course.careerInterests2,
                        careerInterests3: course.careerInterests3,
                        qqi1: course.qqi1,
                        irishSkills: course.irishSkills,
                        fetac1: course.fetac1,
                        noMaths: course.noMaths,
                        fMaths: course.fMaths,
                        hMaths: course.hMaths,
                        science: course.science,
                        language: course.language,
                        searchString: course.searchString,
                        pointsCopy: course.pointsCopy,
                        courseSummary: course.courseSummary,
                        tags: course.tags,
                        sym1: course.sym1,
                        sym2: course.sym2
                    })
                    """,
                    courses=batch
                )
                created += len(batch)
                print(f"Created {created}/{total} courses...")

    return created


def get_all_courses(limit=None, skip=0):
    """Get all courses with optional pagination"""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = "MATCH (c:Course) RETURN c"
    if skip > 0:
        query += f" SKIP {skip}"
    if limit:
        query += f" LIMIT {limit}"

    try:
        with driver.session(database=db) as session:
            result = session.run(query)
            return [dict(record['c']) for record in result]
    except Exception as e:
        # If custom database fails, try default database
        try:
            with driver.session() as session:
                result = session.run(query)
                return [dict(record['c']) for record in result]
        except Exception as fallback_error:
            print(f"Course query error: {str(fallback_error)}")
            return []


def find_course_by_id(course_id):
    """Find a specific course by courseId"""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    try:
        with driver.session(database=db) as session:
            result = session.run(
                "MATCH (c:Course {courseId: $courseId}) RETURN c LIMIT 1",
                courseId=course_id
            )
            record = result.single()
            return dict(record['c']) if record else None
    except Exception as e:
        # If custom database fails, try default database
        try:
            with driver.session() as session:
                result = session.run(
                    "MATCH (c:Course {courseId: $courseId}) RETURN c LIMIT 1",
                    courseId=course_id
                )
                record = result.single()
                return dict(record['c']) if record else None
        except Exception as fallback_error:
            print(f"Course by ID query error: {str(fallback_error)}")
            return None


def search_courses(query_text, limit=50):
    """Search courses by title or code"""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    search_query = """
    MATCH (c:Course)
    WHERE c.courseTitle CONTAINS $searchText OR c.code CONTAINS $searchText
    RETURN c LIMIT $limit
    """

    try:
        with driver.session(database=db) as session:
            result = session.run(search_query, searchText=query_text, limit=limit)
            return [dict(record['c']) for record in result]
    except Exception as e:
        # If custom database fails, try default database
        try:
            with driver.session() as session:
                result = session.run(search_query, searchText=query_text, limit=limit)
                return [dict(record['c']) for record in result]
        except Exception as fallback_error:
            print(f"Course search error: {str(fallback_error)}")
            return []
def get_course_by_level(level):
    """Get course names by QQI level"""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = """
    MATCH (l:Level {value: $level})-[:HAS_COURSE]->(c:Course)
    RETURN c.name AS courseName
    ORDER BY c.name
    """

    try:
        with driver.session(database=db) as session:
            result = session.run(query, level=level)
            return [record["courseName"] for record in result]
    except Exception as e:
        try:
            with driver.session() as session:
                result = session.run(query, level=level)
                return [record["courseName"] for record in result]
        except Exception as fallback_error:
            print(f"Course by level query error: {str(fallback_error)}")
            return []
