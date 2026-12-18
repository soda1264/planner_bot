import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton 
from config import BOT_TOKEN
from tasks import TaskManager

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
manager = TaskManager()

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
@dp.message(Command('add'))
async def cmd_add(message:Message, command: CommandObject):

    if not command.args:
        await message.answer('Напиши задачу так /add Название | Срок')
        return
    
    if '|' not in command.args:
        await message.answer('Нужен разделитель | , вот пример: Купить хлеб | 18:00')
        return

    title, deadline = command.args.split('|', 1)
    title = title.strip()
    deadline = deadline.strip()

    manager.add_task(title,deadline)
    await message.answer(f'Задача добавлена: {title} до {deadline}')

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

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())