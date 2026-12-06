import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
import pytest
from v4.fixtures import example
from v4.schemas import Preference

@pytest.fixture
def comparison():return example()

@pytest.fixture
def prefs():return [Preference(criterion_id=c,weight=w) for c,w in zip(['movilidad','asistencia','comodidad'],[5,4,3])]
