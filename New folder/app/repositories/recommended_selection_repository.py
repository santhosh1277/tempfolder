from flask import current_app

from .db import get_driver


def save_user_selected_recommended_course(email, selected_course):
    """Persist the selected recommendation and link it to the user."""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = """
    MERGE (u:User {email: $email})
    ON CREATE SET u.createdAt = datetime()
    SET u.updatedAt = datetime()

    MERGE (s:userSelectedFromRecommendedCourses {
        email: $email,
        course_name: $course_name
    })
    SET s.title = $title,
        s.skills = $skills,
        s.career_outcomes = $career_outcomes,
        s.next_progression_level = $next_progression_level,
        s.updatedAt = datetime(),
        s.createdAt = coalesce(s.createdAt, datetime())

    MERGE (u)-[r:SELECTED_RECOMMENDED_COURSE]->(s)
    SET r.updatedAt = datetime(),
        r.createdAt = coalesce(r.createdAt, datetime())

    RETURN u.email AS email, s
    """

    params = {
        'email': email.lower(),
        'course_name': selected_course.get('course_name', ''),
        'title': selected_course.get('title', ''),
        'skills': selected_course.get('skills', []),
        'career_outcomes': selected_course.get('career_outcomes', []),
        'next_progression_level': selected_course.get('next_progression_level', '')
    }

    try:
        with driver.session(database=db) as session:
            record = session.run(query, **params).single()
            if not record:
                return None
            return {
                'email': record['email'],
                'selection': dict(record['s'])
            }
    except Exception:
        with driver.session() as session:
            record = session.run(query, **params).single()
            if not record:
                return None
            return {
                'email': record['email'],
                'selection': dict(record['s'])
            }


def get_user_selected_recommended_courses_by_email(email):
    """Fetch saved selected recommendations for a user email."""
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = """
    MATCH (:User {email: $email})-[:SELECTED_RECOMMENDED_COURSE]->(s:userSelectedFromRecommendedCourses)
    RETURN s
    ORDER BY s.updatedAt DESC
    """

    params = {
        'email': email.lower()
    }

    try:
        with driver.session(database=db) as session:
            result = session.run(query, **params)
            return [dict(record['s']) for record in result]
    except Exception:
        with driver.session() as session:
            result = session.run(query, **params)
            return [dict(record['s']) for record in result]
