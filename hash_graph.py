from collections import deque

class Student:
    def __init__(self, reg_no, name, completed_courses=None):
        self.reg_no = str(reg_no)
        self.name = name
        self.completed_courses = set(completed_courses or [])

    def __repr__(self):
        return f"Student({self.reg_no}, {self.name}, completed={sorted(self.completed_courses)})"


class StudentHash:
    """Simple wrapper around Python dict to represent the hash table of students.

    Key: registration number (string)
    Value: Student instance
    """

    def __init__(self):
        self._table = {}

    def add_student(self, student):
        self._table[student.reg_no] = student

    def get_student(self, reg_no):
        return self._table.get(str(reg_no))

    def remove_student(self, reg_no):
        return self._table.pop(str(reg_no), None)

    def update_completed_courses(self, reg_no, completed_courses):
        s = self.get_student(reg_no)
        if s:
            s.completed_courses = set(completed_courses)
            return True
        return False

    def __repr__(self):
        return f"StudentHash({len(self._table)} students)"


class CourseGraph:
    """Directed graph representing courses and their prerequisites.

    We store two maps:
    - prereqs: course -> set(prerequisite courses)
    - dependents: course -> set(courses that depend on this course) (optional, helpful for Kahn)
    """

    def __init__(self):
        self.prereqs = {}
        self.dependents = {}

    def add_course(self, code):
        code = str(code)
        self.prereqs.setdefault(code, set())
        self.dependents.setdefault(code, set())

    def add_prereq(self, course, prereq):
        course = str(course)
        prereq = str(prereq)
        self.add_course(course)
        self.add_course(prereq)
        # edge from prereq -> course
        self.prereqs[course].add(prereq)
        self.dependents[prereq].add(course)

    def get_prereqs(self, course):
        return set(self.prereqs.get(str(course), set()))

    def all_courses(self):
        return set(self.prereqs.keys())

    def detect_cycle_kahn(self):
        # Kahn's algorithm: compute in-degree from prereqs
        in_deg = {c: len(self.prereqs.get(c, ())) for c in self.prereqs}
        q = deque([c for c, d in in_deg.items() if d == 0])
        visited = 0
        while q:
            n = q.popleft()
            visited += 1
            for m in self.dependents.get(n, []):
                in_deg[m] -= 1
                if in_deg[m] == 0:
                    q.append(m)
        return visited != len(in_deg)

    def topological_sort(self):
        # returns (order_list, has_cycle)
        in_deg = {c: len(self.prereqs.get(c, ())) for c in self.prereqs}
        q = deque([c for c, d in in_deg.items() if d == 0])
        order = []
        while q:
            n = q.popleft()
            order.append(n)
            for m in self.dependents.get(n, []):
                in_deg[m] -= 1
                if in_deg[m] == 0:
                    q.append(m)
        has_cycle = len(order) != len(in_deg)
        return order, has_cycle

    def _collect_all_prereqs(self, course, visited=None):
        # depth-first collect all transitive prerequisites of `course`
        if visited is None:
            visited = set()
        course = str(course)
        for p in self.get_prereqs(course):
            if p not in visited:
                visited.add(p)
                self._collect_all_prereqs(p, visited)
        return visited

    def can_take_course(self, student_completed_courses, course):
        needed = self._collect_all_prereqs(course)
        return set(needed).issubset(set(student_completed_courses)), needed

    def __repr__(self):
        return f"CourseGraph({len(self.prereqs)} courses)"
