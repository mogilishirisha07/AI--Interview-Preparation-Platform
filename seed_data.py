"""
seed_data.py
------------
Populates the database with:
  - 1 admin account + 1 demo student account
  - ~45 interview questions across HR / Technical / Aptitude x Easy/Medium/Hard
  - 8 coding practice problems
  - A few sample completed sessions for the demo student so the
    dashboard/charts aren't empty on first run.

Run automatically by app.py on first launch, or manually:
    python seed_data.py
"""

import random
from datetime import datetime, timedelta

from models import User, Question, CodingQuestion, InterviewSession, Answer, Notification
import ai_engine


HR_QUESTIONS = [
    ("Tell me about yourself.", "Easy", "Introduction", "background,skills,experience,goals"),
    ("What are your strengths and weaknesses?", "Easy", "Self-awareness", "strength,weakness,improve,skill"),
    ("Why do you want to work for our company?", "Easy", "Motivation", "company,mission,culture,growth"),
    ("Where do you see yourself in five years?", "Easy", "Career Goals", "career,growth,goal,future"),
    ("Describe a time you faced conflict in a team.", "Medium", "Teamwork", "conflict,team,resolve,communication"),
    ("How do you handle pressure and tight deadlines?", "Medium", "Stress Management", "pressure,deadline,priority,stress"),
    ("Describe a situation where you failed. What did you learn?", "Medium", "Resilience", "failure,learn,mistake,improve"),
    ("How do you prioritize tasks when you have multiple deadlines?", "Medium", "Time Management", "priority,deadline,plan,schedule"),
    ("Tell me about a time you showed leadership.", "Hard", "Leadership", "leadership,initiative,team,decision"),
    ("Why should we hire you over other candidates?", "Hard", "Value Proposition", "unique,value,skills,contribution"),
    ("Describe a time you disagreed with your manager. How did you handle it?", "Hard", "Conflict Resolution", "disagree,manager,communication,respect"),
    ("What motivates you to do your best work?", "Medium", "Motivation", "motivation,drive,passion,goal"),
    ("How do you handle constructive criticism?", "Easy", "Feedback", "feedback,criticism,improve,growth"),
    ("Tell me about a project you are most proud of.", "Medium", "Achievement", "project,proud,impact,result"),
    ("What is your salary expectation?", "Medium", "Negotiation", "salary,expectation,market,negotiate"),
]

TECHNICAL_QUESTIONS = [
    ("What is the difference between a stack and a queue?", "Easy", "Data Structures", "stack,queue,lifo,fifo"),
    ("Explain the concept of Object-Oriented Programming.", "Easy", "OOP", "class,object,inheritance,polymorphism,encapsulation"),
    ("What is the difference between SQL and NoSQL databases?", "Easy", "DBMS", "sql,nosql,relational,schema"),
    ("What is normalization in databases?", "Medium", "DBMS", "normalization,redundancy,database,schema"),
    ("Explain the difference between process and thread.", "Medium", "Operating Systems", "process,thread,memory,execution"),
    ("What is time complexity and why does it matter?", "Easy", "Algorithms", "complexity,big o,performance,algorithm"),
    ("Explain how a hash table works.", "Medium", "Data Structures", "hash,table,key,value,collision"),
    ("What is the difference between REST and GraphQL?", "Medium", "Web Development", "rest,graphql,api,endpoint"),
    ("Explain ACID properties in database transactions.", "Hard", "DBMS", "atomicity,consistency,isolation,durability,transaction"),
    ("What are the SOLID principles in software design?", "Hard", "Software Engineering", "solid,design,principle,software"),
    ("Explain the CAP theorem in distributed systems.", "Hard", "Distributed Systems", "cap,consistency,availability,partition"),
    ("What is the difference between TCP and UDP?", "Medium", "Networking", "tcp,udp,protocol,connection"),
    ("What is a deadlock and how can it be prevented?", "Hard", "Operating Systems", "deadlock,resource,prevention,lock"),
    ("Explain the difference between synchronous and asynchronous programming.", "Medium", "Programming", "synchronous,asynchronous,thread,callback"),
    ("What is Big-O notation? Give examples.", "Easy", "Algorithms", "big o,complexity,notation,algorithm"),
    ("Explain how garbage collection works in Python or Java.", "Hard", "Programming Languages", "garbage,collection,memory,reference"),
    ("What is the difference between an array and a linked list?", "Easy", "Data Structures", "array,linked list,memory,pointer"),
    ("Explain the concept of indexing in databases.", "Medium", "DBMS", "index,database,query,performance"),
    ("What is polymorphism? Give a real-world example.", "Medium", "OOP", "polymorphism,inheritance,method,override"),
    ("Explain the MVC architecture.", "Medium", "Software Engineering", "mvc,model,view,controller"),
]

APTITUDE_QUESTIONS = [
    ("If a train travels 60 km in 45 minutes, what is its speed in km/h?", "Easy", "Speed & Distance", "speed,distance,time,ratio"),
    ("A shopkeeper marks up goods by 20% and gives a discount of 10%. What is his net profit percentage?", "Medium", "Profit & Loss", "profit,loss,discount,percentage"),
    ("Find the next number in the series: 2, 6, 12, 20, 30, ?", "Medium", "Number Series", "series,pattern,number,sequence"),
    ("The average of 5 numbers is 20. If one number is removed, the average becomes 18. What was removed?", "Medium", "Averages", "average,sum,number,removed"),
    ("A can complete a task in 10 days, B in 15 days. How long will they take together?", "Hard", "Time & Work", "work,rate,together,efficiency"),
    ("What is 15% of 240?", "Easy", "Percentages", "percentage,calculation,fraction"),
    ("If the ratio of boys to girls is 3:2 and there are 30 boys, how many girls are there?", "Easy", "Ratio & Proportion", "ratio,proportion,fraction"),
    ("A sum of money doubles itself in 8 years at simple interest. Find the rate of interest.", "Hard", "Simple Interest", "interest,rate,principal,time"),
    ("How many ways can 5 people be seated in a row?", "Medium", "Permutations", "permutation,combination,arrangement"),
    ("Two dice are rolled. What is the probability of getting a sum of 7?", "Hard", "Probability", "probability,dice,outcome,sample space"),
]

CODING_PROBLEMS = [
    {
        "title": "Sum of Two Numbers",
        "description": "Read two integers from input (space-separated on one line) and print their sum.",
        "sample_input": "3 5",
        "sample_output": "8",
        "difficulty": "Easy",
        "starter_code": "a, b = map(int, input().split())\n# TODO: print the sum\n",
    },
    {
        "title": "Check Palindrome",
        "description": "Read a string and print 'YES' if it is a palindrome, otherwise print 'NO'.",
        "sample_input": "madam",
        "sample_output": "YES",
        "difficulty": "Easy",
        "starter_code": "s = input().strip()\n# TODO: check palindrome and print YES/NO\n",
    },
    {
        "title": "Factorial of a Number",
        "description": "Read an integer n and print its factorial.",
        "sample_input": "5",
        "sample_output": "120",
        "difficulty": "Easy",
        "starter_code": "n = int(input())\n# TODO: compute factorial and print it\n",
    },
    {
        "title": "Reverse a List",
        "description": "Read space-separated integers on one line and print them in reverse order, space-separated.",
        "sample_input": "1 2 3 4 5",
        "sample_output": "5 4 3 2 1",
        "difficulty": "Easy",
        "starter_code": "nums = list(map(int, input().split()))\n# TODO: reverse and print space-separated\n",
    },
    {
        "title": "Find Maximum Subarray Sum (Kadane's Algorithm)",
        "description": "Read space-separated integers and print the maximum possible sum of a contiguous subarray.",
        "sample_input": "-2 1 -3 4 -1 2 1 -5 4",
        "sample_output": "6",
        "difficulty": "Medium",
        "starter_code": "nums = list(map(int, input().split()))\n# TODO: implement Kadane's algorithm\n",
    },
    {
        "title": "Count Vowels",
        "description": "Read a string and print the number of vowels (a, e, i, o, u — case-insensitive) it contains.",
        "sample_input": "InterviewPrep",
        "sample_output": "5",
        "difficulty": "Easy",
        "starter_code": "s = input().strip()\n# TODO: count vowels and print the count\n",
    },
    {
        "title": "Two Sum",
        "description": "Read n space-separated integers on the first line and a target integer on the second line. "
                        "Print the 0-based indices of the two numbers that add up to the target, space-separated. "
                        "Assume exactly one solution exists.",
        "sample_input": "2 7 11 15\n9",
        "sample_output": "0 1",
        "difficulty": "Medium",
        "starter_code": "nums = list(map(int, input().split()))\ntarget = int(input())\n# TODO: find the two indices\n",
    },
    {
        "title": "Fibonacci Series",
        "description": "Read an integer n and print the first n Fibonacci numbers, space-separated (starting 0, 1, 1, 2...).",
        "sample_input": "7",
        "sample_output": "0 1 1 2 3 5 8",
        "difficulty": "Medium",
        "starter_code": "n = int(input())\n# TODO: generate and print first n Fibonacci numbers\n",
    },
]


def seed_all(db):
    # ---- Users ----
    admin = User(name="Platform Admin", email="admin@example.com", role="admin")
    admin.set_password("admin123")

    student = User(
        name="Demo Student", email="student@example.com", role="student",
        college="ABC Institute of Engineering", branch="Computer Science", target_role="SDE"
    )
    student.set_password("student123")

    db.session.add_all([admin, student])
    db.session.commit()

    # ---- Interview Questions ----
    question_objs = []
    for question, difficulty, topic, keywords in HR_QUESTIONS:
        question_objs.append(Question(category="HR", topic=topic, difficulty=difficulty,
                                       question=question, ideal_keywords=keywords))
    for question, difficulty, topic, keywords in TECHNICAL_QUESTIONS:
        question_objs.append(Question(category="Technical", topic=topic, difficulty=difficulty,
                                       question=question, ideal_keywords=keywords))
    for question, difficulty, topic, keywords in APTITUDE_QUESTIONS:
        question_objs.append(Question(category="Aptitude", topic=topic, difficulty=difficulty,
                                       question=question, ideal_keywords=keywords))
    db.session.add_all(question_objs)
    db.session.commit()

    # ---- Coding Questions ----
    coding_objs = [CodingQuestion(**cq) for cq in CODING_PROBLEMS]
    db.session.add_all(coding_objs)
    db.session.commit()

    # ---- Demo interview history for the student (so dashboard/charts have data) ----
    sample_answers_pool = [
        "I have strong experience in Python and web development, having built several projects using Flask and REST APIs.",
        "Um, I think maybe I am okay at this, not really sure honestly.",
        "A stack follows LIFO order while a queue follows FIFO order, used in function calls and task scheduling respectively.",
        "I handled a conflict by listening to both sides and proposing a compromise that satisfied the team's deadline.",
        "Normalization reduces data redundancy by organizing tables and defining relationships according to normal forms like 1NF, 2NF, 3NF.",
    ]

    random.seed(42)
    categories = ["HR", "Technical", "Aptitude"]
    for i in range(8):
        cat = random.choice(categories)
        diff = random.choice(["Easy", "Medium", "Hard"])
        pool = [q for q in question_objs if q.category == cat]
        if not pool:
            continue
        picked = random.sample(pool, min(3, len(pool)))

        sess_date = datetime.utcnow() - timedelta(days=(8 - i) * 4)
        session_obj = InterviewSession(
            user_id=student.id, category=cat, difficulty=diff, mode="practice",
            date=sess_date, status="completed", duration=random.randint(180, 600)
        )
        db.session.add(session_obj)
        db.session.commit()

        session_scores = []
        for q in picked:
            ans_text = random.choice(sample_answers_pool)
            scores = ai_engine.evaluate_answer(q.question, ans_text, q.ideal_keywords)
            feedback = ai_engine.generate_feedback(scores, q.question, ans_text)
            ans = Answer(
                session_id=session_obj.id, question_id=q.id, answer=ans_text,
                grammar_score=scores["grammar_score"], relevance_score=scores["relevance_score"],
                technical_score=scores["technical_score"], confidence_score=scores["confidence_score"],
                score=scores["overall"], ai_feedback=feedback, created_at=sess_date,
            )
            db.session.add(ans)
            session_scores.append(scores["overall"])

        session_obj.score = round(sum(session_scores) / len(session_scores), 1) if session_scores else 0
        db.session.commit()

    # ---- Sample notification ----
    db.session.add(Notification(
        user_id=student.id,
        message="Welcome to AI Interview Prep! Start your first mock interview from the dashboard."
    ))
    db.session.commit()
