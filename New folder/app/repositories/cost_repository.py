from flask import current_app
from .db import get_driver

def get_all_costs():
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')

    query = "MATCH (c:County)-[r:HAS_COST_PROFILE]->(cp:CostProfile) RETURN c, r, cp"

    try:
        with driver.session(database=db) as session:
            result = session.run(query)
            return [
                {
                    'county': dict(record['c']),
                    'cost_profile': dict(record['cp'])
                }
                for record in result
            ]
    except Exception as e:
        # If custom database fails, try default database
        try:
            with driver.session() as session:
                result = session.run(query)
                return [
                    {
                        'county': dict(record['c']),
                        'cost_profile': dict(record['cp'])
                    }
                    for record in result
                ]
        except Exception as fallback_error:
            raise ConnectionError(f"Cost query error: {fallback_error}") from fallback_error