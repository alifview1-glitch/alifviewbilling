import json
from channels.generic.websocket import AsyncWebsocketConsumer

class LocalCallSignalingConsumer(AsyncWebsocketConsumer):
    """
    লোকাল বিডিক্স (BDIX) বা মাইক্রোটিক ল্যানের মাধ্যমে সম্পূর্ণ ফ্রি-তে 
    ভিডিও কল ও মেসেজ আদান-প্রদানের জন্য WebRTC সিগন্যালিং ব্যাকএন্ড
    """
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'call_{self.room_name}'

        # কলিং রুমে জয়েন করা
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # রুম থেকে লিভ নেওয়া
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # কাস্টমার বা স্টাফের ব্রাউজার থেকে সিগন্যাল/মেসেজ রিসিভ করা
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type') # 'offer', 'answer', 'candidate', or 'chat'
        payload = data.get('payload')

        # রুমে থাকা অন্য মেম্বার বা স্টাফের কাছে ডাটা ব্রডকাস্ট করা (কোনো ব্যান্ডউইথ খরচ ছাড়া)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'broadcast_signal',
                'message_type': message_type,
                'payload': payload,
                'sender_channel': self.channel_name
            }
        )

    # অন্য পিয়ারকে ডাটা ফরওয়ার্ড করা
    async def broadcast_signal(self, event):
        # নিজে পাঠানো মেসেজ নিজে আবার ব্যাকপ্যাক না পাওয়ার ফিল্টার
        if self.channel_name != event['sender_channel']:
            await self.send(text_data=json.dumps({
                'type': event['message_type'],
                'payload': event['payload']
            }))