"""Idempotent, fictional classroom and curated sample question bank."""
import random
from app.models.db_models import Student, BankQuestion

SECTIONS = ("ITA", "ITB", "ITC")


def seed_assessment_data(db):
    rng = random.Random(2026)
    first = ['Aarav', 'Aditi', 'Ananya', 'Arjun', 'Avani', 'Dev', 'Diya', 'Ishaan', 'Isha', 'Kabir', 'Kavya', 'Meera', 'Nikhil', 'Neha', 'Rohan', 'Riya', 'Saanvi', 'Sahil', 'Tara', 'Vihaan']
    last = ['Sharma', 'Patel', 'Rao', 'Nair', 'Das', 'Shah', 'Singh', 'Mehta', 'Joshi', 'Kapoor', 'Iyer', 'Gupta']
    names = [f'{f} {l}' for f in first for l in last]
    rng.shuffle(names)
    rolls = {r[0] for r in db.query(Student.roll_number).all()}
    for section_index, section in enumerate(SECTIONS):
        for number in range(1, 61):
            roll = f'{section}-{number:03d}'
            if roll not in rolls:
                db.add(Student(roll_number=roll, name=names[section_index * 60 + number - 1], section=section))

    # subject, type, question, answer key, marks, Bloom level
    bank = [
        ('Python', 'MCQ', 'Which Python type is immutable? A) list B) dict C) tuple D) set', 'C) tuple', 1, 'remember'),
        ('Python', 'Short answer', 'Explain the difference between a list and a tuple.', 'Lists are mutable; tuples are immutable. Both are ordered sequences.', 3, 'understand'),
        ('Python', 'Problem', 'Trace this code: total = 0; for i in range(1, 5): total += i. What is total?', '10: the sum of 1, 2, 3, and 4.', 5, 'apply'),
        ('Databases', 'MCQ', 'Which SQL clause filters grouped results? A) WHERE B) HAVING C) ORDER BY D) SELECT', 'B) HAVING', 1, 'remember'),
        ('Databases', 'Short answer', 'Explain primary keys and foreign keys with an example.', 'A primary key uniquely identifies a row. A foreign key references another table, e.g. enrollment.student_id references student.id.', 3, 'understand'),
        ('Databases', 'Problem', 'Write SQL to show each section and its average score from results(section, score), keeping only sections averaging at least 40.', 'SELECT section, AVG(score) FROM results GROUP BY section HAVING AVG(score) >= 40;', 5, 'apply'),
        ('Networks', 'MCQ', 'Which protocol provides reliable, ordered transport? A) UDP B) IP C) TCP D) ARP', 'C) TCP', 1, 'remember'),
        ('Networks', 'Short answer', 'Compare TCP and UDP and give one use case for each.', 'TCP provides reliable ordered delivery, e.g. file transfer. UDP sends datagrams without delivery guarantees, e.g. real-time voice.', 3, 'analyze'),
        ('Networks', 'Problem', 'A 10 MB file is transferred at 20 Mbps. Calculate the ideal transfer time using decimal units and ignoring overhead.', '10 × 8 / 20 = 4 seconds.', 5, 'apply'),
        ('Algorithms', 'MCQ', 'What is binary search time complexity on a sorted array? A) O(n²) B) O(n) C) O(log n) D) O(1)', 'C) O(log n)', 1, 'remember'),
        ('Algorithms', 'Short answer', 'Why does binary search require sorted data?', 'Comparisons allow one half to be discarded only when the ordering guarantees where the target can lie.', 3, 'understand'),
        ('Algorithms', 'Problem', 'Trace binary search for 19 in [3, 7, 11, 15, 19, 23, 27], using zero-based indices.', 'Midpoint 3 gives 15; search indices 4–6. Midpoint 5 gives 23; search index 4. Find 19 at index 4.', 5, 'apply'),
        ('Operating Systems', 'MCQ', 'Which is a necessary condition for deadlock? A) Preemption B) Circular wait C) Unlimited resources D) No sharing', 'B) Circular wait', 1, 'remember'),
        ('Operating Systems', 'Short answer', 'Distinguish a process from a thread.', 'A process has its own address space. Threads share the process address space but have separate stacks and execution state.', 3, 'analyze'),
        ('Operating Systems', 'Problem', 'Three jobs arrive at time 0 with CPU bursts 4, 3, and 2 ms. Under FCFS in that order, calculate mean waiting time.', 'Waiting times are 0, 4, and 7 ms. Mean = 11/3 = 3.67 ms.', 5, 'apply'),
        ('AI and RAG', 'MCQ', 'What does RAG retrieve before generating an answer? A) Relevant source context B) Random tokens C) User passwords D) Model weights', 'A) Relevant source context', 1, 'remember'),
        ('AI and RAG', 'Short answer', 'How does retrieval help reduce unsupported claims in generated answers?', 'It supplies relevant evidence that the model can reference; grounding and verification are still needed.', 3, 'understand'),
        ('AI and RAG', 'Problem', 'A retriever returns 10 documents, 7 relevant. There are 14 relevant documents in total. Calculate precision and recall.', 'Precision = 7/10 = 70%. Recall = 7/14 = 50%.', 5, 'apply'),
    ]
    codes = {r[0] for r in db.query(BankQuestion.code).all()}
    for i, (subject, kind, question, answer, marks, level) in enumerate(bank, 1):
        code = f'SAMPLE-{i:03d}'
        if code not in codes:
            db.add(BankQuestion(code=code, subject=subject, question_type=kind, question=question, answer=answer, marks=marks, rbt_level=level))
    db.commit()
