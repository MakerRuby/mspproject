import pytest
from pydantic import ValidationError


def test_project_create_requires_name():
    from backend.models import ProjectCreate
    with pytest.raises(ValidationError):
        ProjectCreate()  # name 必填


def test_project_create_valid():
    from backend.models import ProjectCreate
    p = ProjectCreate(name="二甲双胍课题", description="研究降糖机制")
    assert p.name == "二甲双胍课题"


def test_literature_create_requires_title_and_project_id():
    from backend.models import LiteratureCreate
    with pytest.raises(ValidationError):
        LiteratureCreate(title="test")  # 缺 project_id
    with pytest.raises(ValidationError):
        LiteratureCreate(project_id=1)  # 缺 title


def test_wiki_status_validates():
    from backend.models import LiteratureCreate
    with pytest.raises(ValidationError):
        LiteratureCreate(project_id=1, title="test", wiki_status="invalid")
