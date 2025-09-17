import types
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, StateFilter
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from database import (is_admin, is_new_foods,
                      is_progress_foods, update_order,
                      add_food, get_foods, get_all_foods, delete_food, query)

from .buttons import register_kb
from .admin_button import (admin_munu_text, admin_menu,
                           order_button, menu_for_food,
                           new_order_food, progress_order_food,
                           menu_food_button, edit_text, update_food)
from aiogram import types
from aiogram.fsm.context import FSMContext

admin_router = Router()


@admin_router.message(Command("admin"))
async def start_admin(message: Message):
    chat_id = message.from_user.id

    user = is_admin(chat_id)

    if user:
        if user[-1]:

            await message.answer(text=admin_munu_text, reply_markup=admin_menu)
        else:
            await message.answer("Siz admin emassiz!!! ")
    else:

        await message.answer("Siz Ro'yhatdan o'tmagansiz, Ro'yhatdan o'ting: ", reply_markup=register_kb)


@admin_router.message(F.text == "🧾 Buyurtmalar")
async def show_order(message: Message):
    text = """📦 Buyurtmalar bo‘limi:\nKerakli turini tanlang 👇"""

    await message.answer(text=text, reply_markup=order_button)


@admin_router.message(F.text == "🆕 New")
async def new_order(message: Message):
    foods = is_new_foods()

    for i in foods:
        await message.answer(
            text=f"🍽 Taom: {i[1]}\n"
                 f"👤 Foydalanuvchi: {i[2]}\n"
                 f"📦 Miqdor: {i[3]} ta\n"
                 f"💵 Narx: {i[4]} so'm\n"
                 f"💵 Umumiy narx: {i[5]:,} so‘m\n"
                 f"🆕 New\n",
            reply_markup=new_order_food(i[0])
        )


@admin_router.message(F.text == "⏳ In Progress")
async def progress_order(message: Message):
    foods = is_progress_foods()

    for i in foods:
        await message.answer(
            text=f"🍽 Taom: {i[1]}\n"
                 f"👤 Foydalanuvchi: {i[2]}\n"
                 f"📦 Miqdor: {i[3]} ta\n"
                 f"💵 Narx: {i[4]} so'm\n"
                 f"💵 Umumiy narx: {i[5]:,} so‘m\n"
                 f"🆕 In Progress\n",
            reply_markup=progress_order_food(i[0])
        )


@admin_router.callback_query(F.data.startswith("new_cancel"))
async def cancel_order(call: CallbackQuery):
    order_id = int(call.data.split("_")[-1])
    update_order(order_id)

    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.edit_text(text="success")


@admin_router.message(F.text == "🍱 Taomlar")
async def menu_foods(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(text=menu_for_food, reply_markup=menu_food_button)


class CreateFood(StatesGroup):
    name = State()
    desc = State()
    image = State()
    price = State()
    quantity = State()

@admin_router.message(lambda msg: msg.text == "🔙 Back")
async def back_to_admin_panel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("🔙 Admin panelga qaytdingiz!", reply_markup=menu_food_button)

@admin_router.message(F.text == "🆕 Create")
async def start_add_food(message: Message, state: FSMContext):
    await state.set_state(CreateFood.name)
    await message.answer("Taom nomini kiriting: ", reply_markup=ReplyKeyboardRemove())


@admin_router.message(CreateFood.name)
async def get_food_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(CreateFood.desc)

    await message.answer("Taomga izoh qoldiring: ")


@admin_router.message(CreateFood.desc)
async def get_food_desc(message: Message, state: FSMContext):
    if len(message.text) < 500:
        await state.update_data(desc=message.text)
        await state.set_state(CreateFood.image)

        await message.answer("Taom rasmini yuboring : ")
    else:
        await message.answer("Taomga izoh uzunligi bir oz ko'proq, qayta kiriting:  ")

@admin_router.callback_query(F.data.startswith("delete_"))
async def delete_food_handler(call: CallbackQuery):
    food_id = int(call.data.split("_")[-1])
    if delete_food(food_id):
        await call.message.delete()
        await call.answer("✅ Taom muvaffaqiyatli o‘chirildi!", show_alert=True)
    else:
        await call.answer("❌ Xatolik yuz berdi!", show_alert=True)



@admin_router.message(CreateFood.image)
async def get_food_image(message: Message, state: FSMContext):
    try:
        image = message.photo[-1]

        file = await message.bot.get_file(image.file_id)
        food = await state.get_data()
        food_name = food.get("name")

        file_path = f"images/{food_name}.jpg"

        await message.bot.download_file(file_path=file.file_path, destination=file_path)

        await state.update_data(image=file_path)
        await state.set_state(CreateFood.price)

        await message.answer("Taom narxini kiriting: ")
    except:

        await message.answer(f"Image yuklshda qandaydir muammo bor , qayta yuboring: ")


@admin_router.message(CreateFood.price)
async def get_food_price(message: Message, state: FSMContext):
    try:
        if message.text.isdigit():
            price = message.text
            await state.update_data(price=price)
            await state.set_state(CreateFood.quantity)

            await message.answer("Taom miqdorini yuboring: ")
        else:
            await message.answer("Taom naxi raqam bo'lishi kerak , qayta kiriting:  ")

    except:
        await message.answer("Taom naxi yuborishda muammo bor , qayta kirting")


@admin_router.message(CreateFood.quantity)
async def get_food_quantity(message: Message, state: FSMContext):
    if message.text.isdigit():

        await state.update_data(quantity=message.text)
        data = await state.get_data()
        await state.clear()
        add_food(data)

        await message.answer("Taom muofaqiyatli saqlandi. ", reply_markup=menu_food_button)
    else:
        await message.answer("Taom miqdori raqam bo'lishi kerak , qayta kiriting:  ")


@admin_router.message(F.text == "✏️ Update")
async def update_food_start(message: Message):
    await message.answer(text=edit_text)

    for i in get_foods():
        await message.answer(text=str(i[1]), reply_markup=update_food(i[0]))


@admin_router.message(F.text == "❌ Delete")
async def show_delete_menu(message: types.Message):
    foods = get_all_foods()

    if not foods:
        await message.answer("🍽 Taomlar mavjud emas.")
        return

    for food in foods:
        food_id, name, price, desc, *rest = food
        img = rest[0] if rest else None
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="❌ O‘chirish", callback_data=f"delete_{food_id}")]
            ]
        )

        if img:
            try:
                await message.answer_photo(
                    photo=img,
                    caption=f"🍽 {name}\n💵 {price:,} so‘m\n{desc}",
                    reply_markup=kb
                )
            except:

                await message.answer(
                    f"🍽 {name}\n💵 {price:,} so‘m\n{desc}",
                    reply_markup=kb
                )
        else:
            await message.answer(
                f"🍽 {name}\n💵 {price:,} so‘m\n{desc}",
                reply_markup=kb
            )


@admin_router.callback_query(F.data.startswith("edit_"))
async def process_edit_food(call: CallbackQuery, state: FSMContext):
    action = call.data.split("_")[1]
    food_id = int(call.data.split("_")[-1])

    if action == "image":
        await call.message.answer("📷 Yangi rasmni yuboring:")
        await state.update_data(food_id=food_id, action="image")
        await state.set_state("update_image")

    elif action == "name":
        await call.message.answer("🍽 Yangi nomni yuboring:")
        await state.update_data(food_id=food_id, action="name")
        await state.set_state("update_name")

    elif action == "price":
        await call.message.answer("💵 Yangi narxni yuboring (faqat son):")
        await state.update_data(food_id=food_id, action="price")
        await state.set_state("update_price")

    elif action == "desc":
        await call.message.answer("📄 Yangi tavsifni yuboring:")
        await state.update_data(food_id=food_id, action="desc")
        await state.set_state("update_desc")

    elif action == "quantity":
        await call.message.answer("🛒 Yangi miqdorni yuboring:")
        await state.update_data(food_id=food_id, action="quantity")
        await state.set_state("update_quantity")


@admin_router.message(StateFilter("update_name"))
async def update_name_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    food_id = data["food_id"]
    new_name = message.text

    query.update_food_name(food_id, new_name)
    await message.answer("✅ Taom nomi yangilandi!")
    await state.clear()


@admin_router.message(StateFilter("update_price"))
async def update_price_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    food_id = data["food_id"]

    try:
        new_price = int(message.text)
    except ValueError:
        await message.answer("❌ Faqat son kiriting!")
        return

    query.update_food_price(food_id, new_price)
    await message.answer("✅ Narx yangilandi!")
    await state.clear()


@admin_router.message(StateFilter("update_desc"))
async def update_desc_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    food_id = data["food_id"]
    new_desc = message.text

    query.update_food_desc(food_id, new_desc)
    await message.answer("✅ Tavsif yangilandi!")
    await state.clear()


@admin_router.message(StateFilter("update_quantity"))
async def update_quantity_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    food_id = data["food_id"]

    try:
        new_quantity = int(message.text)
    except ValueError:
        await message.answer("❌ Faqat son kiriting!")
        return

    query.update_food_quantity(food_id, new_quantity)
    await message.answer("✅ Miqdor yangilandi!")
    await state.clear()


@admin_router.message(StateFilter("update_image"))
async def update_image_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    food_id = data["food_id"]

    if not message.photo:
        await message.answer("❌ Iltimos, rasm yuboring!")
        return

    file_id = message.photo[-1].file_id
    query.update_food_image(food_id, file_id)

    await message.answer("✅ Rasm yangilandi!")
    await state.clear()



@admin_router.message(F.text == "📋 Read")
async def read_foods(message: Message):
    foods = query.get_all_foods()

    if not foods:
        await message.answer("🍽 Hali taom qo‘shilmagan.")
        return

    text = "📋 Taomlar ro‘yxati:\n\n"
    for food in foods:
        food_id, name, price, desc = food
        text += (
            f"🔢 ID: {food_id}\n"
            f"🍽 Nomi: {name}\n"
            f"💵 Narxi: {price:,} so'm\n"
            f"📄 Tavsif: {desc}\n\n"
        )

    await message.answer(text)
