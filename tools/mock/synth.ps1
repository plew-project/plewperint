# Speaks each job in a JSON list with a Windows voice and writes <out>.wav plus
# <out>.words.json (word start times in ms). Used by make-mock-board.py.
param([Parameter(Mandatory)] [string] $JobsFile)

Add-Type -AssemblyName System.Speech
Add-Type -ReferencedAssemblies System.Speech -TypeDefinition @"
using System;
using System.Collections.Generic;
using System.Speech.Synthesis;
using System.Speech.AudioFormat;
public static class MockSynth {
  public static string Speak(string voice, string ssml, string wavPath){
    var words = new List<string>();
    using (var s = new SpeechSynthesizer()){
      s.SelectVoice(voice);
      s.SpeakProgress += (o, e) => words.Add(
        "{\"text\":\"" + e.Text.Replace("\"", "") + "\",\"ms\":" + (long)e.AudioPosition.TotalMilliseconds + "}");
      s.SetOutputToWaveFile(wavPath, new SpeechAudioFormatInfo(16000, AudioBitsPerSample.Sixteen, AudioChannel.Mono));
      s.SpeakSsml(ssml);
      s.SetOutputToNull();
    }
    return "[" + string.Join(",", words) + "]";
  }
}
"@

$jobs = Get-Content -Raw $JobsFile | ConvertFrom-Json
foreach ($j in $jobs) {
  $json = [MockSynth]::Speak($j.voice, $j.ssml, "$($j.out).wav")
  Set-Content -Encoding UTF8 -Path "$($j.out).words.json" -Value $json
  Write-Output "spoke $($j.out)"
}
