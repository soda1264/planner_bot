import json
from datetime import date, datetime, timedelta

class Task:
    def __init__ (self, title:str, deadline: str, done: bool = False):
        self.title = title
        self.deadline = deadline
        self.done = done
    def to_dict(self):
        return {'title':self.title, 'deadline': self.deadline, 'done': self.done}
    def __str__(self):
        return f'Задача {self.title}, дедлайн до {self.deadline}, статус {'Выполнена' if self.done else 'Не выполнена'}'

class TaskManager:
    def __init__(self, tasks: list[Task] | None = None):
        self.tasks = tasks if tasks is not None else []
        self.load_from_file('tasks.json')
    def add_task(self,title:str, deadline:str):
        self.tasks.append(Task(title,deadline))
        self.save_to_file('tasks.json')
    def save_to_file(self, filename:str):
        data = [i.to_dict() for i in self.tasks]
        with open (filename, 'w', encoding = 'utf-8') as f:
            json.dump(data,f, ensure_ascii = False, indent=4)
    def load_from_file(self, filename:str):
        try:
            with open(filename, 'r', encoding ='utf-8') as f:
                data = json.load(f)
                self.tasks = [Task(item['title'],item['deadline'],item['done']) for item in data ]
        except FileNotFoundError:
            self.tasks = []
    def mark_done(self, index: int):
        task = self.tasks[index-1]
        if 1<= index <= len(self.tasks):
            task.done = True
            self.save_to_file('tasks.json')
            return True
        return False
    def delete_task(self,index:int):
        if 1<=index<=len(self.tasks):
            self.tasks.pop(index-1)
            self.save_to_file('tasks.json')
            return True
        return False

def parse_deadline(text:str):
    user_input = text.lower().strip()
    if user_input == 'сегодня':
        return date.today().isoformat()
    if user_input == 'завтра':
        return (date.today() + timedelta(days=1)).isoformat()
    if user_input == 'послезавтра':
        return (date.today()+timedelta(days=2)).isoformat()
    try:
        dt = datetime.strptime(user_input,'%d.%m')
        return dt.replace(year=date.today().year).date().isoformat()
    except ValueError:
        pass
    try:
        dt = datetime.strptime(user_input, '%d.%m.%Y')
        return dt.date().isoformat()
    except ValueError:
        pass
    return None