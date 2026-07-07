from flask import current_app
from .db import get_driver


def get_all_colleges(limit=None, skip=0):
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = "MATCH (c:Colleges) RETURN c"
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
            raise ConnectionError(f"College query error: {fallback_error}") from fallback_error


def get_college_by_id(college_id):
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = "MATCH (c:Colleges {id: $id}) RETURN c"

    try:
        with driver.session(database=db) as session:
            result = session.run(query, id=college_id)
            record = result.single()
            return dict(record['c']) if record else None
    except Exception as e:
        # If custom database fails, try default database
        try:
            with driver.session() as session:
                result = session.run(query, id=college_id)
                record = result.single()
                return dict(record['c']) if record else None
        except Exception as fallback_error:
            raise ConnectionError(f"College by ID query error: {fallback_error}") from fallback_error
