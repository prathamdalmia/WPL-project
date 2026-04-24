import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from .models import User, Chat, Message
from django.views.decorators.csrf import csrf_exempt

def home_view(request):
    if request.user.is_authenticated:
        return redirect('chats')
    return redirect('login')

def signup_view(request):
    if request.method == 'POST':
        data = request.POST
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        pic = data.get('pic', "https://img.freepik.com/premium-vector/anonymous-user-flat-icon-vector-illustration-with-long-shadow_520826-1932.jpg")
        
        if not name or not email or not password:
            return render(request, 'chat/signup.html', {'error': 'Please Enter all the Fields'})
            
        if User.objects.filter(email=email).exists():
            return render(request, 'chat/signup.html', {'error': 'User already exists'})
            
        user = User.objects.create_user(username=email, email=email, password=password, first_name=name, pic=pic)
        login(request, user)
        return redirect('chats')
        
    return render(request, 'chat/signup.html')

def login_view(request):
    if request.method == 'POST':
        data = request.POST
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return render(request, 'chat/login.html', {'error': 'Please Enter all the Fields'})
            
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('chats')
        else:
            return render(request, 'chat/login.html', {'error': 'Invalid Email or Password'})
            
    return render(request, 'chat/login.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def chats_view(request):
    return render(request, 'chat/chats.html', {'user': request.user})

# API Endpoints
@login_required
def search_users(request):
    query = request.GET.get('search', '')
    users = User.objects.filter(
        Q(first_name__icontains=query) | Q(email__icontains=query)
    ).exclude(id=request.user.id)
    
    user_list = [{"_id": u.id, "name": u.first_name, "email": u.email, "pic": u.pic} for u in users]
    return JsonResponse(user_list, safe=False)

def format_chat(chat):
    users = [{"_id": u.id, "name": u.first_name, "email": u.email, "pic": u.pic} for u in chat.users.all()]
    latest = None
    if chat.latest_message:
        latest = {
            "content": chat.latest_message.content,
            "sender": {"_id": chat.latest_message.sender.id, "name": chat.latest_message.sender.first_name}
        }
    return {
        "_id": chat.id,
        "chatName": chat.chat_name,
        "isGroupChat": chat.is_group_chat,
        "users": users,
        "groupAdmin": {"_id": chat.group_admin.id, "name": chat.group_admin.first_name} if chat.group_admin else None,
        "latestMessage": latest,
        "updatedAt": chat.updated_at.isoformat()
    }

@login_required
def fetch_chats(request):
    chats = Chat.objects.filter(users=request.user).order_by('-updated_at')
    chat_list = [format_chat(c) for c in chats]
    return JsonResponse(chat_list, safe=False)

@login_required
@csrf_exempt
def access_chat(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('userId')
        
        if not user_id:
            return JsonResponse({"error": "UserId param not sent with request"}, status=400)
            
        chat = Chat.objects.filter(is_group_chat=False, users=request.user).filter(users__id=user_id).first()
        
        if chat:
            return JsonResponse(format_chat(chat))
        else:
            chat_data = {
                "chat_name": "sender",
                "is_group_chat": False,
            }
            try:
                created_chat = Chat.objects.create(**chat_data)
                created_chat.users.add(request.user, user_id)
                full_chat = Chat.objects.get(id=created_chat.id)
                return JsonResponse(format_chat(full_chat))
            except Exception as e:
                return JsonResponse({"error": str(e)}, status=400)

@login_required
@csrf_exempt
def create_group_chat(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        users_arr = data.get('users', [])
        name = data.get('name')
        
        if not users_arr or not name:
            return JsonResponse({"error": "Please Fill all the fields"}, status=400)
            
        if len(users_arr) < 2:
            return JsonResponse({"error": "More than 2 users are required to form a group chat"}, status=400)
            
        try:
            group_chat = Chat.objects.create(chat_name=name, is_group_chat=True, group_admin=request.user)
            users_arr.append(request.user.id)
            for uid in users_arr:
                group_chat.users.add(uid)
            full_group_chat = Chat.objects.get(id=group_chat.id)
            return JsonResponse(format_chat(full_group_chat))
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

@login_required
def fetch_messages(request, chat_id):
    try:
        messages = Message.objects.filter(chat_id=chat_id).order_by('created_at')
        msg_list = []
        for m in messages:
            msg_list.append({
                "_id": m.id,
                "sender": {"_id": m.sender.id, "name": m.sender.first_name, "pic": m.sender.pic},
                "content": m.content,
                "chat": {"_id": m.chat.id}
            })
        return JsonResponse(msg_list, safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@login_required
@csrf_exempt
def send_message(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        content = data.get('content')
        chat_id = data.get('chatId')
        
        if not content or not chat_id:
            return JsonResponse({"error": "Invalid data passed into request"}, status=400)
            
        try:
            chat = Chat.objects.get(id=chat_id)
            message = Message.objects.create(sender=request.user, content=content, chat=chat)
            
            chat.latest_message = message
            chat.save()
            
            return JsonResponse({
                "_id": message.id,
                "sender": {"_id": message.sender.id, "name": message.sender.first_name, "pic": message.sender.pic},
                "content": message.content,
                "chat": {"_id": chat.id, "users": [{"_id": u.id} for u in chat.users.all()]}
            })
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
