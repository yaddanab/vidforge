#!/usr/bin/env python3
"""
VidForge CLI — Open-Source AI Video Generator
==============================================

Usage:
    vidforge "The rise and fall of Nokia" --style documentary --lang telugu
    
    vidforge --style shorts --lang telugu "3 life lessons from Atomic Habits"
    
    vidforge --list-styles
    vidforge --list-languages
"""

import argparse, sys
from vidforge import VidForge, list_styles

def main():
    parser = argparse.ArgumentParser(
        prog="vidforge",
        description="🎬 VidForge — Open-source AI video generator. One brief in, video out."
    )
    
    parser.add_argument("brief", nargs="?", help="Video topic / brief (plain text)")
    parser.add_argument("--style", "-s", default="documentary",
                       choices=["documentary", "explainer", "shorts", "true-crime", "facts"],
                       help="Video style preset")
    parser.add_argument("--lang", "-l", default="telugu",
                       help="Language code (telugu, hindi, english, tamil, etc.)")
    parser.add_argument("--duration", "-d", type=int, default=600,
                       help="Target duration in seconds (default: 600)")
    parser.add_argument("--voice", "-v", default="",
                       help="ElevenLabs voice ID")
    parser.add_argument("--output", "-o", default=".",
                       help="Output directory")
    parser.add_argument("--list-styles", action="store_true",
                       help="List available video styles")
    parser.add_argument("--list-languages", action="store_true",
                       help="List supported languages")
    parser.add_argument("--dry-run", action="store_true",
                       help="Show what would be generated without creating video")
    
    args = parser.parse_args()
    
    if args.list_styles:
        print("\n🎬 Available Video Styles:\n")
        list_styles()
        return
    
    if args.list_languages:
        print("\n🌐 Supported Languages:\n")
        for lang in ["telugu", "hindi", "tamil", "kannada", "malayalam", 
                      "english", "spanish", "french", "german", "japanese"]:
            print(f"  {lang}")
        print("\n  (Any language supported — just specify the code)")
        return
    
    if not args.brief:
        parser.print_help()
        print("\n📝 Examples:")
        print('  vidforge "The rise and fall of Nokia" --style documentary --lang telugu')
        print('  vidforge "3 life lessons" --style shorts')
        print('  vidforge --list-styles')
        return
    
    if args.dry_run:
        print(f"""
╔══════════════════════════════════════════════╗
║  🎬 VidForge — Dry Run                        ║
║  Brief: {args.brief[:40]:<40} ║
║  Style: {args.style:<36} ║
║  Language: {args.lang:<33} ║
║  Duration: ~{args.duration}s ({args.duration//60} min){'':<18} ║
╚══════════════════════════════════════════════╝
""")
        print("  Would run: Script → Voice → Visuals → Music → Compose → Export")
        return
    
    vf = VidForge()
    video_path = vf.generate(
        brief=args.brief,
        style=args.style,
        language=args.lang,
        duration=args.duration,
        voice_id=args.voice,
        output_dir=args.output,
    )
    
    print(f"\n🎉 Done! Video: {video_path}")

if __name__ == "__main__":
    main()
