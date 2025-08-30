import unittest
from services.stt_service import transcribe_audio

class TestSTTService(unittest.TestCase):
    def test_transcribe_nonexistent_file(self):
        # Test with nonexistent file, should handle gracefully
        text = transcribe_audio("nonexistent.wav")
        self.assertEqual(text, "")  # Assuming it returns empty string

if __name__ == '__main__':
    unittest.main()