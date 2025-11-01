import psycopg2
from datetime import datetime
import asyncio
from aiogram import Bot ,Dispatcher ,types,F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.fsm.state import State,StatesGroup

conn=psycopg2.connect(
    host="localhost",
    database="bot",
    port=5432,
    user="postgres",
    password="02032004"
)
cursor=conn.cursor()
cursor.execute('''create table if not exists products(
id serial primary key, 
name varchar(50),
description varchar(50),
price numeric(10,2),
quantity int,
created_at date
)''')
conn.commit()

bot=Bot(token='8395887234:AAHVW5M8M4jp1EVZQKLiQxOSy3KQPZluf44')
dp=Dispatcher()

key1 = KeyboardButton(text='/create')
key2 = KeyboardButton(text='/read')
key3 = KeyboardButton(text='/update')
key4 = KeyboardButton(text='/delete')
keys = ReplyKeyboardMarkup(keyboard=[[key1, key2], [key3, key4]], resize_keyboard=True)

class ProductState(StatesGroup):
    name = State()
    description = State()
    price = State()
    quantity = State() 

class ProductStateUpdate(StatesGroup):
    id = State()
    name = State()
    description = State()
    price = State()
    quantity = State()

class ProductStateDelete(StatesGroup):
    id = State()

class Products():
    def __init__(self, id=None, name=None, description=None, price=None, quantity=None, date=None):
        self.id = id
        self.name = name
        self.description = description
        self.price = price 
        self.quantity = quantity
        self.date = date

    async def save(self):
        cursor.execute('''insert into products (name, description, price, quantity, created_at) values (%s, %s, %s, %s, %s) returning id''', 
                       (self.name, self.description, self.price, self.quantity, self.date))
        conn.commit()

    async def new_update(self):
        cursor.execute('''update products set name=%s, description=%s, price=%s, quantity=%s, created_at=%s where id=%s''', 
                       (self.name, self.description, self.price, self.quantity, self.date, self.id))
        conn.commit()

    async def delete(self):    
        cursor.execute('delete from products where id=%s', (self.id,))
        conn.commit()    

    @staticmethod
    def get_all():
        cursor.execute('select * from products')
        return cursor.fetchall()   

@dp.message(Command('start'))
async def start(message:types.Message):
    await message.answer('Салом чи мехоҳед:',reply_markup=keys)

@dp.message(Command('create'))
async def add(message:types.Message,state:FSMContext):
    await message.answer('Номи маҳсулот:')
    await state.set_state(ProductState.name)   

@dp.message(ProductState.name)
async def get_name(message:types.Message,state:FSMContext):
    await state.update_data(name=message.text)
    await message.answer('Тавсифи маҳсулот:')
    await state.set_state(ProductState.description)

@dp.message(ProductState.description)
async def get_desc(message:types.Message,state:FSMContext):
    await state.update_data(description=message.text)
    await message.answer('Нархи маҳсулот:')
    await state.set_state(ProductState.price)

@dp.message(ProductState.price)
async def get_price(message:types.Message,state:FSMContext):
    await state.update_data(price=message.text)
    await message.answer('Миқдори маҳсулот:')
    await state.set_state(ProductState.quantity)

@dp.message(ProductState.quantity)
async def get_price(message:types.Message,state:FSMContext):
    await state.update_data(quantity=message.text)
    data = await state.get_data()
    created_at = datetime.now()
    try:
        product = Products(name=data['name'], description=data['description'], price=data['price'], quantity=data['quantity'], date=created_at)
        await product.save()
        await message.answer('Маҳсулот илова шуд ', reply_markup=keys)
        await state.clear() 
    except:
        await message.answer('Хатогӣ рух дод ')    

@dp.message(Command('read'))
async def get_all_product(message:types.Message):
    data=Products.get_all()
    if not data:
        await message.answer('Маҳсулот вуҷуд надорад.')
    else:
        for i in data:
            await message.answer(f'ID: {i[0]}\nНом: {i[1]}\nТавсиф: {i[2]}\nНарх: {i[3]} сомонӣ\nМиқдор: {i[4]}\nСана: {i[5]}', reply_markup=keys)

@dp.message(Command('update'))
async def update(message:types.Message,state:FSMContext):
    await message.answer("ID-и маҳсулотро ворид кунед:")
    await state.set_state(ProductStateUpdate.id)

@dp.message(ProductStateUpdate.id)
async def get_id(message:types.Message,state:FSMContext):
    await state.update_data(id=message.text)
    await message.answer('Номи нав ворид кунед:')
    await state.set_state(ProductStateUpdate.name)

@dp.message(ProductStateUpdate.name)
async def get_name(message:types.Message,state:FSMContext):
    await state.update_data(name=message.text)
    await message.answer('Тавсифи нав ворид кунед:')
    await state.set_state(ProductStateUpdate.description)

@dp.message(ProductStateUpdate.description)
async def get_desc(message:types.Message,state:FSMContext):
    await state.update_data(description=message.text)
    await message.answer('Нархи нав ворид кунед:')
    await state.set_state(ProductStateUpdate.price)

@dp.message(ProductStateUpdate.price)
async def get_price(message:types.Message,state:FSMContext):
    await state.update_data(price=message.text)
    await message.answer('Миқдори нав ворид кунед:')
    await state.set_state(ProductStateUpdate.quantity)

@dp.message(ProductStateUpdate.quantity)
async def get_quan(message: types.Message, state: FSMContext):
    await state.update_data(quantity=message.text)
    data = await state.get_data()
    created_at = datetime.now()
    product = Products(id=data['id'],name=data['name'],description=data['description'], price=data['price'],quantity=data['quantity'], date=created_at)
    try:
        await product.new_update()
        await message.answer('Маҳсулот навсози шуд ', reply_markup=keys)
        await state.clear()
    except:
        await message.answer('Хатоги шуд')        

@dp.message(Command('delete'))
async def delete_start(message: types.Message, state: FSMContext):
    await message.answer("ID-и маҳсулотро барои нест кардан ворид кунед:")
    await state.set_state(ProductStateDelete.id)

@dp.message(ProductStateDelete.id)
async def get_id(message:types.Message,state:FSMContext):
    await state.update_data(id=message.text)
    data = await state.get_data()
    product = Products(id=data['id'])
    try:
        await product.delete()
        await message.answer('Маҳсулот нест шуд ', reply_markup=keys)
        await state.clear()
    except:
        await message.answer('Хатогӣ рух дод ')   

@dp.message()
async def default_message(message: types.Message):
    await message.answer("Ман танҳо фармонҳои зеринро мефаҳмам:\n/create\n/read\n/update\n/delete")

if __name__=='__main__':
    dp.run_polling(bot)
