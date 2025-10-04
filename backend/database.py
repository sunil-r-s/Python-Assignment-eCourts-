from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
import json

Base = declarative_base()

class CaseQuery(Base):
    __tablename__ = 'case_queries'
    
    id = Column(Integer, primary_key=True)
    case_type = Column(String(50), nullable=False)
    case_number = Column(String(50), nullable=False)
    year = Column(String(10), nullable=False)
    court_type = Column(String(50))
    state = Column(String(50))
    raw_response = Column(Text)
    success = Column(Boolean, default=False)
    error_message = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        def to_dict(self):
            return {
                'id': self.id,
                'case_type': self.case_type,
                'case_number': self.case_number,
                'year': self.year,
                'court_type': self.court_type,
                'state': self.state,
                'success': self.success,
                'error_message': self.error_message,
                'timestamp': self.timestamp.isoformat() if self.timestamp is not None else None
            }

class Database:
    def __init__(self, db_url=None):
        if db_url is None:
            db_url = os.getenv('DATABASE_URL', 'sqlite:///ecourts.db')
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def save_query(self, case_type, case_number, year, court_type, state, 
                   raw_response, success, error_message=None):
        query = CaseQuery(
            case_type=case_type,
            case_number=case_number,
            year=year,
            court_type=court_type,
            state=state,
            raw_response=json.dumps(raw_response) if raw_response else None,
            success=success,
            error_message=error_message
        )
        self.session.add(query)
        self.session.commit()
        return query.to_dict()
    
    def get_recent_queries(self, limit=50):
        queries = self.session.query(CaseQuery)\
                             .order_by(CaseQuery.timestamp.desc())\
                             .limit(limit).all()
        return [q.to_dict() for q in queries]
    
    def get_query_by_id(self, query_id):
        query = self.session.query(CaseQuery).filter_by(id=query_id).first()
        return query.to_dict() if query else None