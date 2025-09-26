import sys
import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError
import wave


def synthesize_and_save_audio(text_to_synthesize, filename):
    """
    Calls AWS Polly to synthesize speech and save it to a WAV file.

    Args:
        text_to_synthesize (str): The text to convert to speech.
        filename (str): The name of the output WAV file.
    """
    # Create an Amazon Polly client
    try:
        polly = boto3.client("polly", region_name=os.getenv("AWS_REGION", "us-east-1"))
    except BotoCoreError as error:
        print(f"Error initializing Polly client: {error}")
        return

    if not text_to_synthesize.strip():
        print(f"Skipping empty line for file: {filename}")
        return

    # Request speech synthesis with PCM output format to manually handle WAV
    try:
        response = polly.synthesize_speech(
            Text="<speak>" + text_to_synthesize + "</speak>",
            OutputFormat="pcm",
            VoiceId="Matthew",  # Change the voice ID as needed
            SampleRate="8000",
            TextType='ssml',
        )
    except (BotoCoreError, ClientError) as error:
        print(f"Error calling Polly API: {error}")
        return

    # Save the audio stream to a WAV file
    if "AudioStream" in response:
        with wave.open(filename, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Polly's PCM output is mono
            wav_file.setsampwidth(2)  # 16-bit samples
            wav_file.setframerate(8000)
            wav_file.writeframes(response["AudioStream"].read())
        print(f"Audio saved to '{filename}'")
    else:
        print("No AudioStream was found in the response.")


def main():
    """
    Main function to handle command-line arguments and run the synthesis.
    """
    # Check if a text file path was provided
    if len(sys.argv) < 2:
        print("Usage: python radio-text2speech.py <path_to_text_file>")
        print("Please provide a path to a text file with lines to convert.")
        sys.exit(1)

    text_filepath = sys.argv[1]

    if not os.path.isfile(text_filepath):
        print(f"Error: The file '{text_filepath}' does not exist.")
        sys.exit(1)

    try:
        with open(text_filepath, 'r') as file:
            # Read each line from the file and process it
            for i, line in enumerate(file):
                processed_line = line.strip()
                if processed_line:  # Ignore empty lines
                    filename = "".join(c for c in processed_line if c.isalnum() or c.isspace()).rstrip()
                    filename = filename[:30].replace(" ", "_") + ".wav"  # Keep filename short and valid

                    print(f"Processing line {i + 1}: '{processed_line}'...")
                    synthesize_and_save_audio(processed_line, filename)
    except IOError as e:
        print(f"Error reading file: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
