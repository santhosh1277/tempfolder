from ..repositories.college_repository import get_all_colleges, get_college_by_id


def list_colleges(limit=None, skip=0):
    return get_all_colleges(limit=limit, skip=skip)


def get_college(college_id):
    return get_college_by_id(college_id)
