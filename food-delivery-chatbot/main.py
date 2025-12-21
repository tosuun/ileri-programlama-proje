from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import db_helper
import generic_helper
import bot_handler

# Gerekli kütüphaneleri ve modülleri yüklüyoruz

# FastAPI uygulamasını başlatıyoruz
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# CORS ayarları: Başka yerlerden gelen isteklere izin veriyoruz (önemli!)

# Devam eden siparişleri burada tutuyoruz (Database yerine geçici hafıza gibi)
inprogress_orders = {}
# Komutları dosyadan yüklüyoruz
commands = bot_handler.load_commands()

@app.get("/orders")
async def get_orders():
    # Tüm siparişleri getir, mutfak ekranı için lazım
    return db_helper.get_all_orders()

@app.post("/update_status")
async def update_status(request: Request):
    payload = await request.json()
    order_id = payload.get("order_id")
    status = payload.get("status")
    db_helper.update_order_status(order_id, status)
    return {"status": "success"}

@app.post("/delete_order")
async def delete_order_api(request: Request):
    # Siparişi silme fonksiyonu, mutfaktan iptal edilirse
    payload = await request.json()
    order_id = payload.get("order_id")
    db_helper.delete_order(order_id)
    return {"status": "success"}

@app.post("/")
async def handle_request(request: Request):
    # Kullanıcıdan gelen mesajları burada karşılıyoruz (Webhook)
    
    payload = await request.json()

    
    intent = payload['queryResult']['intent']['displayName']
    parameters = payload['queryResult']['parameters']
    output_contexts = payload['queryResult']['outputContexts']
    query_text = payload['queryResult'].get('queryText', '')
    
    # Session ID'yi çekiyoruz ki kiminle konuştuğumuzu bilelim
    session_id = generic_helper.extract_session_id(output_contexts[0]['name'])

    print(f"DEBUG: Received Intent: '{intent}'")
    print(f"DEBUG: Received Parameters: {parameters}")

    
    command_response = bot_handler.process_message(query_text, commands)
    if command_response:
        # Eğer basit bir komutsa (saat, merhaba vs) hemen cevap ver
        return JSONResponse(content={
            "fulfillmentText": command_response
        })

    intent_handler_dict = {
        'order.add - context: ongoing-order': add_to_order,
        'order.remove - context: ongoing-order': remove_from_order,
        'order.complete - context: ongoing-order': complete_order,
        'track.order - context: ongoing-tracking': track_order,
        'order.add': add_to_order,
        'order.remove': remove_from_order,
        'order.complete': complete_order,
        'track.order': track_order,
        'menu.show': show_menu,
        'price.check': check_price
    }
    
    if intent in intent_handler_dict:
        # İlgili fonksiyonu çalıştır
        return intent_handler_dict[intent](parameters, session_id)
    else:
        # Ne dediğini anlamadıysak hata dön
        return JSONResponse(content={
            "fulfillmentText": f"Üzgünüm, bunu anlayamadım (Algılanan Intent: {intent}). Lütfen tekrar dener misiniz?"
        })

def show_menu(parameters: dict, session_id: str):
    # Menüyü veritabanından çekip gösteriyoruz
    menu_str = db_helper.get_menu()
    if menu_str:
        fulfillment_text = f"İşte menümüz: {menu_str}. Neden güzel bir İskender ile başlamıyoruz?"
    else:
        fulfillment_text = "Menüyü şu an görüntüleyemiyorum."

    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def check_price(parameters: dict, session_id: str):
    # Fiyat sorma fonksiyonu
    food_items = parameters.get("food-item", [])
    if not food_items:
        return JSONResponse(content={
            "fulfillmentText": "Hangi yemeğin fiyatını öğrenmek istiyorsunuz?"
        })
        
    if isinstance(food_items, str):
        food_items = [food_items]
        
    response_parts = []
    for item in food_items:
        price = db_helper.get_price(item)
        if price:
            response_parts.append(f"{item}: {int(price)} TL")
        else:
            response_parts.append(f"{item} menümüzde bulunmuyor.")
            
    fulfillment_text = ", ".join(response_parts)
            
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def add_to_order(parameters: dict, session_id: str):
    # Siparişe ekleme yapıyoruz
    food_items = parameters.get("food-item", [])
    quantities = parameters.get("number", [])

    if not isinstance(food_items, list):
        food_items = [food_items]
    if not isinstance(quantities, list):
        quantities = [quantities]
        
    
    if len(quantities) < len(food_items):
        quantities.extend([1] * (len(food_items) - len(quantities)))

    new_food_dict = {}
    
    
    for item, qty in zip(food_items, quantities):
        
        # En yakın yemek ismini bul (kullanıcı yanlış yazmış olabilir)
        real_name = db_helper.get_closest_food_name(item)
        if real_name:
            new_food_dict[real_name] = qty
        else:
           
            pass

    if not new_food_dict:
        return JSONResponse(content={
            "fulfillmentText": "Ne yemek istediğinizi tam anlayamadım. Menümüzde Lahmacun, Kebap, İskender var. Hangisinden istersiniz?"
        })

    if session_id in inprogress_orders:
        current_food_dict = inprogress_orders[session_id]
        
        for item, qty in new_food_dict.items():
            if item in current_food_dict:
                # Zaten varsa üstüne ekle
                current_food_dict[item] += qty
            else:
                current_food_dict[item] = qty
        inprogress_orders[session_id] = current_food_dict
    else:
        inprogress_orders[session_id] = new_food_dict

    order_str = generic_helper.get_str_from_food_dict(inprogress_orders[session_id])
    
    # Öneri Mantığı
    recommendation = ""
    # Türkçe karakterleri düzeltiyoruz ki sorun çıkmasın
    ordered_items_lower = [item.replace("İ", "i").lower() for item in food_items]
    
    if any("kebap" in item for item in ordered_items_lower):
        recommendation = "Yanına buz gibi bir Şalgam Suyu veya Ayran ister misiniz?"
    elif any("lahmacun" in item for item in ordered_items_lower):
        recommendation = "Lahmacunun yanına bol köpüklü bir Ayran harika gider!"
    elif any("künefe" in item for item in ordered_items_lower):
        recommendation = "Tatlıdan sonra bir Çay ikram edelim mi?"
    elif any("iskender" in item for item in ordered_items_lower):
        recommendation = "İskenderin üzerine Künefe yemek adettendir, ekleyelim mi?"
    else:
        recommendation = "Başka bir arzunuz var mı?"

    fulfillment_text = f"Harika seçim! {order_str} siparişinize eklendi. {recommendation}"

    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def remove_from_order(parameters: dict, session_id: str):
    # Siparişten ürün çıkarma
        return JSONResponse(content={
            "fulfillmentText": "Siparişinizi bulamıyorum. Lütfen önce sipariş verin."
        })
        
    food_items = parameters.get("food-item", [])
    if not isinstance(food_items, list):
        food_items = [food_items]

    current_food_dict = inprogress_orders[session_id]
    removed_items = []
    
    for item in food_items:
        if item in current_food_dict:
            removed_items.append(item)
            del current_food_dict[item]
            
    if len(removed_items) > 0:
        fulfillment_text = f"{', '.join(removed_items)} siparişinizden çıkarıldı."
    else:
        fulfillment_text = "Bu ürün zaten siparişinizde yok."

    if len(current_food_dict.keys()) == 0:
        fulfillment_text += " Siparişiniz şu an boş!"
    else:
        order_str = generic_helper.get_str_from_food_dict(current_food_dict)
        fulfillment_text += f" Kalanlar: {order_str}"
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def complete_order(parameters: dict, session_id: str):
    # Siparişi tamamlama ve veritabanına kaydetme
    if session_id not in inprogress_orders:
        fulfillment_text = "Henüz bir siparişiniz yok. 'Lahmacun istiyorum' diyerek başlayabilirsiniz."
    else:
        order = inprogress_orders[session_id]
        order_id = save_to_db(order)
        if order_id == -1:
            fulfillment_text = "Sistemsel bir hata oluştu, lütfen garsonu çağırın."
        else:
            order_total = db_helper.get_total_order_price(order_id)
            fulfillment_text = f"Siparişiniz alınmıştır! 🎉\n Sipariş No: {order_id}\n Toplam Tutar: {order_total} TL\n En kısa sürede kapınızda! Afiyet olsun."
            
        del inprogress_orders[session_id]
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def save_to_db(order: dict):
    # Veritabanına kaydederken toplam tutarı hesaplıyoruz
    total_price = 0
    for item, quantity in order.items():
        price = db_helper.get_price(item)
        if price is None:
             price = 0
        total_price += price * quantity
        
    next_order_id = db_helper.insert_order(total_price, order)
    return next_order_id

def track_order(parameters: dict, session_id: str):
    # Sipariş durumunu sorgulama
    order_id = parameters.get('order_id')
    if not order_id: 
         fulfillment_text = "Sipariş numarasını anlayamadım. Lütfen tekrar eder misiniz?"
    else:
        order_status = db_helper.get_order_status(int(order_id))
        if order_status:
            fulfillment_text = f"Sipariş durumu (No: {int(order_id)}): {order_status}"
        else:
            fulfillment_text = f"{int(order_id)} numaralı bir sipariş bulamadım."
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })
