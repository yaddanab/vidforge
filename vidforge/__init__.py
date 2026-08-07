"""
VidForge — Open-Source AI Video Generator
==========================================
Core engine. One brief in, publish-ready video out.

Usage:
    from vidforge import VidForge
    
    vf = VidForge()
    vf.generate(
        brief="The rise and fall of Nokia — how the world's biggest phone company disappeared",
        style="documentary",
        language="telugu",
        duration=600  # 10 minutes
    )
"""

import os, json, yaml, tempfile, hashlib, time
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# ── Data Models ─────────────────────────────────────────────

@dataclass
class VideoStyle:
    """Pre-built visual/config template for a video type."""
    name: str
    description: str
    colors: dict = field(default_factory=dict)
    fonts: dict = field(default_factory=dict)
    music_genre: str = "ambient"
    pacing: str = "medium"  # slow, medium, fast
    transitions: str = "fade"
    captions: bool = True
    aspect_ratio: str = "16:9"  # 16:9, 9:16, 1:1
    fps: int = 30
    bitrate: str = "12M"

@dataclass
class VideoConfig:
    """Complete configuration for a video generation run."""
    brief: str
    style: VideoStyle
    language: str = "telugu"
    duration: int = 600  # seconds (10 min default)
    voice_id: str = ""
    output_dir: str = ""
    output_name: str = ""

@dataclass
class VideoAsset:
    """A single visual asset (image, clip, text overlay)."""
    type: str  # image, video, text, ai_image
    path: str = ""
    prompt: str = ""
    text: str = ""
    duration: float = 5.0  # seconds on screen
    transition: str = "fade"


# ── Style Registry ──────────────────────────────────────────

STYLES = {}

def register_style(style: VideoStyle):
    """Register a video style preset."""
    STYLES[style.name] = style

def load_styles():
    """Load all built-in styles from configs/ directory."""
    config_dir = Path(__file__).parent.parent / "configs"
    if config_dir.exists():
        for f in config_dir.glob("*.yaml"):
            data = yaml.safe_load(f.read_text())
            style = VideoStyle(**data)
            register_style(style)

# Built-in styles
register_style(VideoStyle(
    name="documentary",
    description="Cinematic documentary style — dark, moody, narrative",
    colors={"bg": [5, 5, 15], "primary": [220, 220, 225], "accent": [200, 50, 50]},
    music_genre="cinematic",
    pacing="medium",
    transitions="fade",
    captions=True,
    fps=24,
))

register_style(VideoStyle(
    name="explainer",
    description="Clean educational explainer — bright, modern, slide-based",
    colors={"bg": [15, 23, 42], "primary": [248, 250, 252], "accent": [245, 158, 11]},
    music_genre="lofi",
    pacing="medium",
    transitions="fade",
    captions=True,
    fps=30,
))

register_style(VideoStyle(
    name="shorts",
    description="Vertical short-form — fast-paced, hook-driven, captioned",
    colors={"bg": [10, 10, 20], "primary": [255, 255, 255], "accent": [255, 50, 100]},
    music_genre="upbeat",
    pacing="fast",
    transitions="cut",
    captions=True,
    aspect_ratio="9:16",
    fps=30,
    bitrate="8M",
))

register_style(VideoStyle(
    name="true-crime",
    description="Dark true crime documentary — tense, moody, suspenseful",
    colors={"bg": [3, 3, 10], "primary": [210, 210, 220], "accent": [160, 20, 20]},
    music_genre="dark_ambient",
    pacing="slow",
    transitions="fade",
    captions=True,
    fps=24,
))

register_style(VideoStyle(
    name="facts",
    description="Fast facts / Bright Side style — energetic, colorful, punchy",
    colors={"bg": [20, 15, 5], "primary": [255, 245, 230], "accent": [255, 170, 20]},
    music_genre="upbeat",
    pacing="fast",
    transitions="cut",
    captions=True,
    fps=30,
))


# ── Core Engine ─────────────────────────────────────────────

class VidForge:
    """Main video generation engine."""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        load_styles()
    
    def generate(self, brief: str, style: str = "documentary", 
                 language: str = "telugu", duration: int = 600,
                 voice_id: str = "", output_dir: str = "") -> str:
        """
        Generate a complete video from a brief.
        
        Args:
            brief: Text description of the video topic
            style: Style preset name (documentary, explainer, shorts, true-crime, facts)
            language: Target language code
            duration: Target duration in seconds
            voice_id: ElevenLabs voice ID (optional)
            output_dir: Output directory (optional)
        
        Returns:
            Path to the generated video file
        """
        if style not in STYLES:
            raise ValueError(f"Unknown style '{style}'. Available: {list(STYLES.keys())}")
        
        video_style = STYLES[style]
        output_dir = Path(output_dir or os.getcwd())
        output_dir.mkdir(exist_ok=True)
        
        # Generate unique ID for this video
        video_id = hashlib.md5(f"{brief}{style}{time.time()}".encode()).hexdigest()[:8]
        
        print(f"""
╔══════════════════════════════════════════════╗
║  🎬 VidForge v0.1 — Open-Source AI Video Gen ║
║  Style: {style:<36} ║
║  Language: {language:<33} ║
║  ID: {video_id:<38} ║
╚══════════════════════════════════════════════╝
""")
        
        # Phase 1: Script
        print("━ PHASE 1/5: Script Generation ━")
        script = self._generate_script(brief, language, video_style)
        
        # Phase 2: Voiceover
        print("━ PHASE 2/5: Voiceover Generation ━")
        voiceover_path = self._generate_voiceover(script, language, voice_id, output_dir, video_id)
        
        # Phase 3: Visuals
        print("━ PHASE 3/5: Visual Generation ━")
        assets = self._generate_visuals(script, video_style, output_dir, video_id)
        
        # Phase 4: Music
        print("━ PHASE 4/5: Audio Mix ━")
        music_path = self._select_music(video_style, output_dir)
        
        # Phase 5: Compose
        print("━ PHASE 5/5: Video Composition ━")
        video_path = self._compose_video(assets, voiceover_path, music_path, 
                                          video_style, output_dir, video_id)
        
        print(f"\n✅ Video generated: {video_path}")
        return str(video_path)
    
    def _generate_script(self, brief: str, language: str, style: VideoStyle) -> str:
        """Generate script from brief using AI or template."""
        api_key = os.getenv("OPENAI_API_KEY", "")
        
        if api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key)
                
                system = f"You are a professional {language} scriptwriter. Write engaging, conversational scripts."
                user = f"Write a video script in {language} about: {brief}\nStyle: {style.description}\nInclude scene markers like [SCENE 1], [SCENE 2] etc."
                
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                    temperature=0.7, max_tokens=3000,
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"  ⚠️ OpenAI error: {e}")
        
        # Fallback: structured template from brief
        scenes = brief.split(".")[:8]
        script = ""
        for i, scene in enumerate(scenes):
            if scene.strip():
                script += f"[SCENE {i+1}]\n{scene.strip()}.\n\n"
        script += f"[OUTRO]\nThanks for watching. Subscribe for more {language} videos.\n"
        return script
    
    def _generate_voiceover(self, script: str, language: str, voice_id: str, 
                            output_dir: Path, video_id: str) -> Path:
        """Generate voiceover using available TTS engine."""
        voiceover_path = output_dir / f"{video_id}_voice.mp3"
        api_key = os.getenv("ELEVENLABS_API_KEY", "")
        
        if api_key:
            try:
                import requests
                vid = voice_id or "AZnzlk1XvdvUeBnXmlld"
                clean = script.replace("[SCENE", "").replace("]", "").replace("**", "")
                
                r = requests.post(
                    f"https://api.elevenlabs.io/v1/text-to-speech/{vid}",
                    headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                    json={
                        "text": clean[:5000],
                        "model_id": "eleven_multilingual_v2",
                        "voice_settings": {"stability": 0.35, "similarity_boost": 0.70,
                                          "style": 0.20, "use_speaker_boost": True, "speed": 0.92}
                    }
                )
                if r.status_code == 200:
                    voiceover_path.write_bytes(r.content)
                    print(f"  ✅ Voiceover: ElevenLabs")
                    return voiceover_path
            except Exception as e:
                print(f"  ⚠️ ElevenLabs error: {e}")
        
        # Fallback: macOS say command
        try:
            import subprocess
            clean = script.replace("[SCENE", "").replace("]", "")[:1000]
            txt = output_dir / f"{video_id}_script.txt"
            aiff = output_dir / f"{video_id}_voice.aiff"
            txt.write_text(clean)
            subprocess.run(["say", "-v", "Lekha", "-f", str(txt), "-o", str(aiff)], 
                          capture_output=True, timeout=60)
            subprocess.run(["ffmpeg", "-y", "-i", str(aiff), "-codec:a", "libmp3lame",
                          "-b:a", "128k", str(voiceover_path)], capture_output=True)
            print(f"  ⚠️ Voiceover: macOS TTS (lower quality)")
            return voiceover_path
        except:
            print(f"  ⚠️ No TTS available. Creating silent video.")
            return voiceover_path
    
    def _generate_visuals(self, script: str, style: VideoStyle, 
                          output_dir: Path, video_id: str) -> list:
        """Generate visual assets from script."""
        from PIL import Image, ImageDraw, ImageFont
        
        assets = []
        scenes = []
        current_scene = None
        current_text = []
        
        for line in script.split('\n'):
            if line.startswith('[SCENE') or line.startswith('[OUTRO'):
                if current_scene:
                    scenes.append((current_scene, '\n'.join(current_text)))
                current_scene = line.strip('[]')
                current_text = []
            else:
                current_text.append(line)
        if current_scene:
            scenes.append((current_scene, '\n'.join(current_text)))
        
        if not scenes:
            scenes = [("MAIN", script)]
        
        w, h = (1080, 1920) if style.aspect_ratio == "9:16" else (1920, 1080)
        
        try:
            f_h1 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 56)
            f_body = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 32)
            f_sm = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
        except:
            f_h1 = f_body = f_sm = ImageFont.load_default()
        
        bg = tuple(style.colors["bg"])
        fg = tuple(style.colors["primary"])
        accent = tuple(style.colors["accent"])
        
        for idx, (scene_name, scene_text) in enumerate(scenes):
            img = Image.new("RGB", (w, h), bg)
            draw = ImageDraw.Draw(img)
            
            # Scene number badge
            num = idx + 1
            draw.rounded_rectangle([40, 40, 120, 120], radius=20, fill=accent)
            draw.text((80, 80), str(num), fill=fg, font=f_h1, anchor="mm")
            
            # Scene title
            draw.text((150, 60), scene_name, fill=accent, font=f_h1)
            
            # Scene content
            lines = [l.strip() for l in scene_text.split('\n') if l.strip()][:6]
            y = 180
            for line in lines:
                line = line[:90]
                draw.text((80, y), line, fill=fg, font=f_body)
                y += 100
            
            # Bottom branding bar
            draw.rectangle([0, h-60, w, h], fill=accent)
            draw.text((w//2, h-30), "VidForge · Open Source AI Video Generator", 
                     fill=fg, font=f_sm, anchor="mm")
            
            asset_path = output_dir / f"{video_id}_scene_{idx:03d}.png"
            img.save(asset_path)
            assets.append(VideoAsset(
                type="image", path=str(asset_path), 
                duration=max(3.0, len(scene_text.split()) * 0.3),
                transition=style.transitions
            ))
        
        print(f"  ✅ {len(assets)} scenes generated")
        return assets
    
    def _select_music(self, style: VideoStyle, output_dir: Path) -> Optional[Path]:
        """Select background music matching the style."""
        music_dir = Path.home() / "VidForge" / "music"
        genre_files = {
            "cinematic": music_dir.glob("*cinematic*"),
            "dark_ambient": music_dir.glob("*dark*"),
            "lofi": music_dir.glob("*lofi*"),
            "upbeat": music_dir.glob("*upbeat*"),
            "ambient": music_dir.glob("*ambient*"),
        }
        
        matches = list(genre_files.get(style.music_genre, []))
        if not matches:
            # Fallback: any music file
            matches = list(music_dir.glob("*.mp3"))
        
        if matches:
            print(f"  ✅ Music: {matches[0].name}")
            return matches[0]
        
        print(f"  ⚠️ No music found in {music_dir}")
        return None
    
    def _compose_video(self, assets: list, voiceover_path: Path, music_path: Optional[Path],
                       style: VideoStyle, output_dir: Path, video_id: str) -> Path:
        """Compose final video using FFmpeg (reliable, no Python deps)."""
        import subprocess
        
        video_path = output_dir / f"{video_id}_final.mp4"
        
        # Filter only existing image assets
        png_assets = [a for a in assets if a.path and Path(a.path).exists()]
        if not png_assets:
            print(f"  ⚠️ No visual assets to compose")
            return video_path
        
        # Use individual -loop inputs (more reliable than concat demuxer)
        input_args = []
        filter_parts = []
        for i, a in enumerate(png_assets):
            input_args.extend(["-loop", "1", "-t", str(a.duration), "-i", str(a.path)])
            w, h = (1080, 1920) if style.aspect_ratio == "9:16" else (1920, 1080)
            filter_parts.append(
                f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=yuv420p[v{i}]"
            )
        
        v_concat = "".join(f"[v{i}]" for i in range(len(png_assets)))
        filter_parts.append(f"{v_concat}concat=n={len(png_assets)}:v=1:a=0,format=yuv420p[vout]")
        
        cmd = ["ffmpeg", "-y"] + input_args + [
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-b:v", style.bitrate, "-r", str(style.fps), "-preset", "fast"]
        
        # Add audio inputs (inputs are AFTER all image inputs)
        img_count = len(png_assets)
        if voiceover_path and voiceover_path.exists():
            cmd.extend(["-i", str(voiceover_path)])
        if music_path and music_path.exists():
            cmd.extend(["-i", str(music_path)])
        
        # Audio mixing
        has_voice = voiceover_path and voiceover_path.exists()
        has_music = music_path and music_path.exists()
        
        vfilter = ";".join(filter_parts)
        
        if has_voice and has_music:
            cmd.extend([
                "-filter_complex",
                f"{vfilter};"
                f"[{img_count}:a]volume=1.0[a1];[{img_count+1}:a]volume=0.06[a2];"
                f"[a1][a2]amix=inputs=2:duration=first[aout]",
                "-map", "[vout]", "-map", "[aout]"
            ])
        elif has_voice:
            cmd.extend(["-vf", vfilter, "-map", "[vout]", "-map", f"{img_count}:a"])
        else:
            cmd.extend(["-vf", vfilter, "-map", "[vout]"])
        
        cmd.extend([
            "-shortest",
            "-movflags", "+faststart",
            str(video_path)
        ])
        
        print(f"  🎬 Rendering with FFmpeg...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if video_path.exists() and video_path.stat().st_size > 1000:
            print(f"  ✅ Video rendered: {video_path}")
        else:
            print(f"  ❌ FFmpeg failed: {result.stderr[:200]}")
            # Fallback: copy first image as placeholder
            import shutil
            shutil.copy(png_assets[0].path, video_path)
        
        return video_path


# ── Convenience Functions ───────────────────────────────────

def generate(brief: str, style: str = "documentary", language: str = "telugu", **kwargs) -> str:
    """Quick one-liner to generate a video."""
    vf = VidForge()
    return vf.generate(brief, style=style, language=language, **kwargs)


def list_styles():
    """List available video styles."""
    load_styles()
    for name, style in STYLES.items():
        print(f"  {name:20s} — {style.description}")
