import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton 
from config import BOT_TOKEN
from tasks import TaskManager
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
manager = TaskManager()

class AddStateGroup(StatesGroup):
    waiting_for_title = State()
    waiting_for_deadline = State()
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='/list'), KeyboardButton(text='/add')],
        [KeyboardButton(text='/done'), KeyboardButton(text='/delete')],
    ],
    resize_keyboard = True
)

@dp.message(Command('start'))
async def cmd_start(message:Message):
    await message.answer('Привет, я бот ежедневник', reply_markup=main_kb)

@dp.message(Command('list'))
async def cmd_list(message:Message):

    if not manager.tasks:
        await message.answer('Задач пока нет')
        return
    lines = []
    for i,task in enumerate(manager.tasks, start = 1):
        lines.append(f'{i}. {task}')
    text = '\n'.join(lines)
    await message.answer(text)

@dp.message(Command('done'))
async def cmd_done(message: Message, command: CommandObject):
    if not command.args:
        await message.answer('Напиши номер задачи: /done 1')
        return
    if not command.args.isdigit():
        await message.answer('Нужно указать число')
        return
    index = int(command.args)
    if manager.mark_done(index):
        await message.answer(f'Задача {index} выполнена')
    else: 
        await message.answer(f'Задачи с таким номером нет')

@dp.message(Command('delete'))
async def cmd_delete(message: Message, command: CommandObject):
    if not command.args:
        await message.answer('Напиши номер задачи: /delete 1')
        return
    if not command.args.isdigit():
        await message.answer('Нужно указать число')
        return
    index = int(command.args)
    if manager.delete_task(index):
        await message.answer(f'Задача {index} удалена')
    else:
        await message.answer('Задачи с таким номером нет')

@dp.message(Command('add'))
async def start_add(message: Message, state: FSMContext):
    await message.answer('Напиши название задачи')
    await state.set_state(AddStateGroup.waiting_for_title)

@dp.message(AddStateGroup.waiting_for_title)
async def process_title(message: Message, state: FSMContext):
    await state.update_data(title = message.text)
    await message.answer('Теперь укажите дедлайн')
    await state.set_state(AddStateGroup.waiting_for_deadline)

@dp.message(AddStateGroup.waiting_for_deadline)
async def process_deadline(message:Message, state: FSMContext):
    data = await state.get_data()
    title = data['title']
    deadline = message.text

    manager.add_task(title,deadline)
    await state.clear()
    await message.answer(f'Задача {title} (срок: {deadline}) добавлена!')

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())