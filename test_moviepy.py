from moviepy import ImageClip, AudioFileClip

# Create a simple ImageClip (3 seconds, plain red)
clip = ImageClip(color=(255, 0, 0), duration=3)  # red background
clip.write_videofile("test_video.mp4", fps=24)

print("MoviePy test video created successfully!")
