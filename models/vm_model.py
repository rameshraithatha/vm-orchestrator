from sqlalchemy import Column, String
from storage.db import Base


class VMModel(Base):
    __tablename__ = "vms"

    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    image = Column(String)
    flavor = Column(String)
    status = Column(String)