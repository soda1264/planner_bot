import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton 
from config import BOT_TOKEN
from tasks import TaskManager, parse_deadline
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
manager = TaskManager()

class AddStateGroup(StatesGroup):
    waiting_for_title = State()
    waiting_for_deadline = State()

class DoneStateGroup(StatesGroup):
    waiting_for_index = State()

class DeleteStateGroup(StatesGroup):
    waiting_for_index = State()

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='/list'), KeyboardButton(text='/add')],
        [KeyboardButton(text='/done'), KeyboardButton(text='/delete')],
        [KeyboardButton(text = '/cancel')]
    ],
    resize_keyboard = True
)

@dp.message(Command('start'))
async def cmd_start(message:Message):
    await message.answer('Привет, я бот ежедневник', reply_markup=main_kb)

@dp.message(Command('cancel'))
async def cmd_cancel(message:Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        await message.answer('Нечего отменять')
        return
    await state.clear()
    await message.answer('Действие отменено')

@dp.message(Command('list'))
async def cmd_list(message:Message):

    if not manager.tasks:
        await message.answer('Задач пока нет')
        return
    lines = []
    tasks_sorted = sorted(manager.tasks,key= lambda x: x.deadline)
    for i,task in enumerate(tasks_sorted, start = 1):
        lines.append(f'{i}. {task}')
    text = '\n'.join(lines)
    await message.answer(text)

@dp.message(Command('done'))
async def cmd_done(message: Message, state: FSMContext):
    if manager.tasks:
        await message.answer("Введите номер задачи")
        await state.set_state(DoneStateGroup.waiting_for_index)
    else:
        await message.answer('Задач пока что нету')
        await state.clear()

@dp.message(DoneStateGroup.waiting_for_index)
async def process_done_index(message: Message, state: FSMContext):
    if message.text and message.text.isdigit():
        data = int(message.text)
        if 1<=data<=len(manager.tasks):
            manager.mark_done(data)
            await message.answer(f'Задача {manager.tasks[data-1]} выполнена!')
            await state.clear()
            return
    await message.answer('Задачи с таким номером нет. Попробуй ещё раз:')

@dp.message(Command('delete'))
async def cmd_delete(message: Message, state: FSMContext):
    if manager.tasks:
        await message.answer('Введите номер задачи')
        await state.set_state(DeleteStateGroup.waiting_for_index)
    else:
        await message.answer('Задач пока что нету')
        await state.clear()

@dp.message(DeleteStateGroup.waiting_for_index)
async def process_delete_index(message: Message, state: FSMContext):
    if message.text and message.text.isdigit():
        data = int(message.text)
        if 1<=data<=len(manager.tasks):
            delete_task = manager.tasks[data-1]
            manager.delete_task(data)
            await message.answer(f'Задача {delete_task} удалена')
            await state.clear()
            return
    await message.answer('Задачи с таким номером нет. Попробуй ещё раз:')

@dp.message(Command('add'))
async def cmd_add(message: Message, state: FSMContext):
    await message.answer('Напиши название задачи')
    await state.set_state(AddStateGroup.waiting_for_title)

@dp.message(AddStateGroup.waiting_for_title)
async def process_title(message: Message, state: FSMContext):
    if not message.text:
        await message.answer('Отправьте дедлайн текстом пж')
        return
    await state.update_data(title = message.text)
    await message.answer('Теперь укажите дедлайн')
    await state.set_state(AddStateGroup.waiting_for_deadline)

@dp.message(AddStateGroup.waiting_for_deadline)
async def process_deadline(message:Message, state: FSMContext):
    if not message.text:
        await message.answer('Отправьте дедлайн текстом пж')
        return
    parsed_deadline = parse_deadline(message.text)
    if parsed_deadline is None:
        await message.answer('Не понял дату. Напиши например: сегодня, завтра, 20.12 или 20.12.2026')
        return
    data = await state.get_data()
    title = data['title']

    manager.add_task(title,parsed_deadline)
    await state.clear()
    await message.answer(f'Задача {title} (срок: {parsed_deadline}) добавлена!')

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())