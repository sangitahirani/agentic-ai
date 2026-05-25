
from RoomStyleTransfer import RoomStyleTransfer

styler = RoomStyleTransfer()

styler.stylize(
    room_video_path="/Users/skynetworktelevisionlimited/Downloads/genai-project/room_style_transfer/inputs/room1.mp4",
    style_video_path="/Users/skynetworktelevisionlimited/Downloads/genai-project/room_style_transfer/inputs/room2.mp4",
    output_path="/Users/skynetworktelevisionlimited/Downloads/genai-project/room_style_transfer//output.mp4",
    prompt="modern luxury interior room, i have given you refernce of romm2.mp4, make room1.mp4 look like room2.mp4, high-end architectural design, aesthetic lighting, ultra realistic, same type of wardobe, bed design ",
)