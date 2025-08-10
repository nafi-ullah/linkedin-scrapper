import sqlite3
import json
from datetime import datetime
from typing import Dict, Any, Optional
from config import Config

class DatabaseManager:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or Config.DATABASE_PATH
        
    def create_tables(self):
        """Create the necessary tables for storing LinkedIn profile data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create main user profile table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                linkedin_id TEXT UNIQUE NOT NULL,
                full_name TEXT,
                headline TEXT,
                location TEXT,
                industry TEXT,
                summary TEXT,
                profile_picture_url TEXT,
                profile_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create about section table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS about_sections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                content TEXT,
                section_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create experience table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS experiences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                title TEXT,
                company TEXT,
                location TEXT,
                duration TEXT,
                description TEXT,
                start_date TEXT,
                end_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create education table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS education (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                school TEXT,
                degree TEXT,
                field_of_study TEXT,
                duration TEXT,
                start_date TEXT,
                end_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create projects table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                title TEXT,
                description TEXT,
                url TEXT,
                duration TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create skills table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                skill_name TEXT,
                skill_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create certifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS certifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                name TEXT,
                issuing_organization TEXT,
                issue_date TEXT,
                expiration_date TEXT,
                credential_id TEXT,
                credential_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create languages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS languages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                language TEXT,
                proficiency TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        # Create volunteer experience table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS volunteer_experience (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_profile_id INTEGER,
                role TEXT,
                organization TEXT,
                duration TEXT,
                description TEXT,
                start_date TEXT,
                end_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_profile_id) REFERENCES user_profiles (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def store_profile(self, profile_data: Dict[str, Any]) -> str:
        """Store LinkedIn profile data in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Insert main profile data
            cursor.execute('''
                INSERT OR REPLACE INTO user_profiles 
                (linkedin_id, full_name, headline, location, industry, summary, 
                 profile_picture_url, profile_url, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                profile_data.get('linkedin_id'),
                profile_data.get('full_name'),
                profile_data.get('headline'),
                profile_data.get('location'),
                profile_data.get('industry'),
                profile_data.get('summary'),
                profile_data.get('profile_picture_url'),
                profile_data.get('profile_url'),
                datetime.now()
            ))
            
            user_profile_id = cursor.lastrowid
            
            # Store about sections
            if 'about' in profile_data:
                for about_item in profile_data['about']:
                    cursor.execute('''
                        INSERT INTO about_sections (user_profile_id, content, section_type)
                        VALUES (?, ?, ?)
                    ''', (user_profile_id, about_item.get('content'), about_item.get('type')))
            
            # Store experiences
            if 'experience' in profile_data:
                for exp in profile_data['experience']:
                    cursor.execute('''
                        INSERT INTO experiences 
                        (user_profile_id, title, company, location, duration, description, start_date, end_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        user_profile_id, exp.get('title'), exp.get('company'), exp.get('location'),
                        exp.get('duration'), exp.get('description'), exp.get('start_date'), exp.get('end_date')
                    ))
            
            # Store education
            if 'education' in profile_data:
                for edu in profile_data['education']:
                    cursor.execute('''
                        INSERT INTO education 
                        (user_profile_id, school, degree, field_of_study, duration, start_date, end_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        user_profile_id, edu.get('school'), edu.get('degree'), edu.get('field_of_study'),
                        edu.get('duration'), edu.get('start_date'), edu.get('end_date')
                    ))
            
            # Store projects
            if 'projects' in profile_data:
                for project in profile_data['projects']:
                    cursor.execute('''
                        INSERT INTO projects (user_profile_id, title, description, url, duration)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        user_profile_id, project.get('title'), project.get('description'),
                        project.get('url'), project.get('duration')
                    ))
            
            # Store skills
            if 'skills' in profile_data:
                for skill in profile_data['skills']:
                    cursor.execute('''
                        INSERT INTO skills (user_profile_id, skill_name, skill_type)
                        VALUES (?, ?, ?)
                    ''', (user_profile_id, skill.get('name'), skill.get('type')))
            
            # Store certifications
            if 'certifications' in profile_data:
                for cert in profile_data['certifications']:
                    cursor.execute('''
                        INSERT INTO certifications 
                        (user_profile_id, name, issuing_organization, issue_date, expiration_date, credential_id, credential_url)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        user_profile_id, cert.get('name'), cert.get('issuing_organization'),
                        cert.get('issue_date'), cert.get('expiration_date'), cert.get('credential_id'),
                        cert.get('credential_url')
                    ))
            
            # Store languages
            if 'languages' in profile_data:
                for lang in profile_data['languages']:
                    cursor.execute('''
                        INSERT INTO languages (user_profile_id, language, proficiency)
                        VALUES (?, ?, ?)
                    ''', (user_profile_id, lang.get('language'), lang.get('proficiency')))
            
            # Store volunteer experience
            if 'volunteer_experience' in profile_data:
                for vol in profile_data['volunteer_experience']:
                    cursor.execute('''
                        INSERT INTO volunteer_experience 
                        (user_profile_id, role, organization, duration, description, start_date, end_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        user_profile_id, vol.get('role'), vol.get('organization'), vol.get('duration'),
                        vol.get('description'), vol.get('start_date'), vol.get('end_date')
                    ))
            
            conn.commit()
            return profile_data.get('linkedin_id', str(user_profile_id))
            
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def get_profile(self, linkedin_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a profile from the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get main profile
            cursor.execute('SELECT * FROM user_profiles WHERE linkedin_id = ?', (linkedin_id,))
            profile_row = cursor.fetchone()
            
            if not profile_row:
                return None
            
            # Get about sections
            cursor.execute('SELECT content, section_type FROM about_sections WHERE user_profile_id = ?', (profile_row[0],))
            about_sections = [{'content': row[0], 'type': row[1]} for row in cursor.fetchall()]
            
            # Get experiences
            cursor.execute('SELECT title, company, location, duration, description, start_date, end_date FROM experiences WHERE user_profile_id = ?', (profile_row[0],))
            experiences = [{'title': row[0], 'company': row[1], 'location': row[2], 'duration': row[3], 'description': row[4], 'start_date': row[5], 'end_date': row[6]} for row in cursor.fetchall()]
            
            # Get education
            cursor.execute('SELECT school, degree, field_of_study, duration, start_date, end_date FROM education WHERE user_profile_id = ?', (profile_row[0],))
            education = [{'school': row[0], 'degree': row[1], 'field_of_study': row[2], 'duration': row[3], 'start_date': row[4], 'end_date': row[5]} for row in cursor.fetchall()]
            
            # Get projects
            cursor.execute('SELECT title, description, url, duration FROM projects WHERE user_profile_id = ?', (profile_row[0],))
            projects = [{'title': row[0], 'description': row[1], 'url': row[2], 'duration': row[3]} for row in cursor.fetchall()]
            
            # Get skills
            cursor.execute('SELECT skill_name, skill_type FROM skills WHERE user_profile_id = ?', (profile_row[0],))
            skills = [{'name': row[0], 'type': row[1]} for row in cursor.fetchall()]
            
            # Get certifications
            cursor.execute('SELECT name, issuing_organization, issue_date, expiration_date, credential_id, credential_url FROM certifications WHERE user_profile_id = ?', (profile_row[0],))
            certifications = [{'name': row[0], 'issuing_organization': row[1], 'issue_date': row[2], 'expiration_date': row[3], 'credential_id': row[4], 'credential_url': row[5]} for row in cursor.fetchall()]
            
            # Get languages
            cursor.execute('SELECT language, proficiency FROM languages WHERE user_profile_id = ?', (profile_row[0],))
            languages = [{'language': row[0], 'proficiency': row[1]} for row in cursor.fetchall()]
            
            # Get volunteer experience
            cursor.execute('SELECT role, organization, duration, description, start_date, end_date FROM volunteer_experience WHERE user_profile_id = ?', (profile_row[0],))
            volunteer_experience = [{'role': row[0], 'organization': row[1], 'duration': row[2], 'description': row[3], 'start_date': row[4], 'end_date': row[5]} for row in cursor.fetchall()]
            
            return {
                'linkedin_id': profile_row[1],
                'full_name': profile_row[2],
                'headline': profile_row[3],
                'location': profile_row[4],
                'industry': profile_row[5],
                'summary': profile_row[6],
                'profile_picture_url': profile_row[7],
                'profile_url': profile_row[8],
                'created_at': profile_row[9],
                'updated_at': profile_row[10],
                'about': about_sections,
                'experience': experiences,
                'education': education,
                'projects': projects,
                'skills': skills,
                'certifications': certifications,
                'languages': languages,
                'volunteer_experience': volunteer_experience
            }
            
        finally:
            conn.close() 