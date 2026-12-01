

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

### Pydantic Model for Player
class PlayerDetail(BaseModel):
  id:str
  name:str
  position:str
  externalIds:Dict[str, Any]
  refereeType:Optional[str]=None

class TeamDetail(BaseModel):
  id:str
  name:str
  players:List[PlayerDetail]

class GameMetaData(BaseModel):
  id: str
  year: int
  month: int
  day: int
  description: str
  homeTeam: TeamDetail
  awayTeam: TeamDetail

### Pydantic Model for BasketballMarkings
class Chance(BaseModel):
    id: str
    possessionId: str
    season: int
    period: int
    offTeamId: str
    defTeamId: str
    outcome: str
    ptsScored: int

class Shot(BaseModel):
    id: str
    gameId: str
    season: int
    period: int
    chanceId: str
    possessionId: str
    shooterId: str
    region: str
    three: bool
    outcome: bool
    fouled: bool
    assisted: bool
    distance: float
    shotType: str
    catchAndShoot: bool
    contested: bool
    shotClock: Optional[float] = None

class Pick(BaseModel):
    id: str
    chanceId: str
    possessionId: str
    direct: bool
    offTeamId: str
    defTeamId: str
    ballhandlerId: str
    screenerId: str
    ballhandlerDefId: Optional[str] = None
    screenerDefId: Optional[str] = None
    bhrDefType: Optional[str] = None
    scrDefType: Optional[str] = None
    rollPop: Optional[str] = None
    bhrOutcomes: List[str] = Field(default_factory=list)

class BasketballMarkings(BaseModel):
    chances: List[Chance] = Field(default_factory=list)
    shots: List[Shot] = Field(default_factory=list)
    picks: List[Pick] = Field(default_factory=list)
