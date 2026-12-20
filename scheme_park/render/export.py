"""
export.py 
imperative shell: saving frames as svg and recording png frames to sew into a video
can be called for each sketch
pressing s = save the next frame as an SVG file 
pressing r = start or stop recording 
"""
from pathlib import Path 
import py5 

_save_next_frame = False #s was pressed so the next frame is saved
_saving_this_frame = False #the current frame is saved 
_recording = False #r is on: save every frame for a video

def handle_key(key: str) -> None:
    """s: save the next frame as an SVG. r: start/stop recording"""
    global _save_next_frame, _recording
    if key == 's':
        _save_next_frame = True 
    if key == 'r':
        _recording = not _recording

def begin_frame(sketch_name: str) -> None:
    """called in draw(): if s is pressed starts saving svg"""
    global _save_next_frame, _saving_this_frame
    _saving_this_frame = _save_next_frame
    _save_next_frame = False 
    if _saving_this_frame: 
        path = f"exports/{sketch_name}/frame_{py5.frame_count:05d}.svg"
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        py5.begin_record(py5.SVG, path)

def end_frame(sketch_name: str) -> None:
    """called last in draw(): finished saving svg and saves video is recording"""
    if _saving_this_frame:
        py5.end_record()
    if _recording:
        py5.save_frame(f"exports/{sketch_name}/video_frames/frame_#####.png")