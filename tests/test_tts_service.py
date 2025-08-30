import unittest
import os
from pathlib import Path
from services.tts_service import generate_audio

class TestTTSService(unittest.TestCase):
    def test_generate_audio(self):
        # Test generating audio for short text
        output_path = "tests/test_output.wav"
        try:
            generate_audio("Olá, teste!", output_path)
            # Check if file was created
            self.assertTrue(os.path.exists(output_path))
            # Optionally check if file is not empty
            self.assertGreater(os.path.getsize(output_path), 0)
        finally:
            # Clean up
            if os.path.exists(output_path):
                os.remove(output_path)

if __name__ == '__main__':
    unittest.main()