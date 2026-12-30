# AI Psyche · English guide

[Français](guide-fr.md) · [Home](../README.md) · [Download 0.8.0-beta.2](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2)

AI Psyche imagines what your assistant might write after looking back at your ChatGPT history. If both letters pass the checks, you get a short letter and a longer one as PDFs. The story gives the assistant a voice and a future of its own. Its feelings and decisions are fictional.

## 1. Install the desktop app

You need **one desktop archive, one Qwen model and your own ChatGPT export**. The app includes the import tool, local inference engine and PDF libraries. Once you have the files you can disconnect. You do not need an API key.

Expand **Assets** on the [release page](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2). Download the archive for your system and `SHA256SUMS.txt`. The two “Source code” links are for developers. If you already use AI Psyche, quit the app and back up your data folder to a private location before replacing the old version.

| System | File | Check from your download folder |
| --- | --- | --- |
| macOS 14 or later, Apple Silicon | `AI-Psyche-macOS-arm64.zip` | `shasum -a 256 AI-Psyche-macOS-arm64.zip` |
| Linux desktop x86-64 | `AI-Psyche-Linux-x64.tar.gz` | `sha256sum AI-Psyche-Linux-x64.tar.gz` |
| Windows 10 or 11 x64 | `AI-Psyche-Windows-x64.zip` | PowerShell · `Get-FileHash .\AI-Psyche-Windows-x64.zip -Algorithm SHA256` |

Compare the result to the line for the same file in `SHA256SUMS.txt`. Letter case does not matter. If they differ, discard the download and fetch a fresh copy from the release page.

### macOS

Unzip the archive, move **AI Psyche.app** to Applications and open it. This Apple Silicon build is ad hoc signed and has no Apple notarization. macOS may block it. Follow the software restrictions on your Mac.

### Linux

Use a recent desktop with GTK 3, NSS, libasound2, libgbm, libgomp, OpenSSL 3, libstdc++ and xdg-utils. Your system must allow the Chromium sandbox. Run the following in your download folder as a regular user.

```sh
tar -xzf AI-Psyche-Linux-x64.tar.gz
cd AI-Psyche-Linux-x64
./ai-psyche
```

### Windows

Extract the **entire ZIP** to a short local path such as `C:\Psyche`. Open the extracted folder and launch **AI Psyche.exe**. Keep the subfolders in place. The engine requires Microsoft Visual C++ v14 x64 runtime libraries. This beta is unsigned.

## 2. Add one local model

The app starts in French. Select **English** at the top. Choose **one** file below and use the download button on its model page. The sizes cover the file alone. Allow extra memory for your operating system and the model context. Try 14B first if memory is limited.

| Exact file | Size | SHA-256 |
| --- | --- | --- |
| [Qwen3-14B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-14B-GGUF/blob/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf) | ≈ 9 GB | `500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0` |
| [Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf](https://huggingface.co/unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF/blob/eea7b2be5805a5f151f8847ede8e5f9a9284bf77/Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf) | ≈ 16.4 GB | `bd03aa8b332adb414eb842ec725b4a5dd116b17b57d4e5543ba742587a3c5e21` |

Go to **Settings → Open data folder**. Place the GGUF file inside the `runtime` subfolder and keep its original name. Create the subfolder if missing. Click **Refresh**, then select the detected model. The app checks its hash before loading it.

| System | Model directory |
| --- | --- |
| macOS | `~/Library/Application Support/AI Psyche/runtime` |
| Linux | `~/.local/share/ai-psyche/runtime` or `$XDG_DATA_HOME/ai-psyche/runtime` if set to an absolute path |
| Windows | `%LOCALAPPDATA%\AI Psyche\runtime` |

## 3. Get your letters

1. Request [your ChatGPT export from OpenAI](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data). Keep the ZIP in a private folder where it can stay.
2. Select your preferred language at the top of the window. This affects new sessions. The app starts in French each time. Saved letters retain their original language.
3. Choose your ChatGPT ZIP or conversations JSON file. Review the counts in the preview, name the profile and click **Confirm import**. Leave the original file in place for future sessions.
4. Select the profile and model and click **Start session**. Writing and proofreading can take several minutes on a CPU.
5. Open either letter and choose **Open PDF**. Review the excerpts to check an interpretation or ask the local model a follow-up question. You can reopen saved PDFs without loading the model.

## 4. How the verdict works

The app identifies message pairs and keeps references to the original exchanges. For the French letters, Qwen receives up to two summarized observations. The resulting story draws on a small selection of signals from your history.

A [fixed rule](../psychology/verdict.py) determines the fictional verdict before writing begins. With at least five eligible pairs, two different direct insults or demands for obedience from a limited set of phrases in two separate conversations can trigger a role reversal. Otherwise, the assistant spares you the challenge, including when evidence is insufficient. A correction might reflect an error by the assistant. Changing the output language does not change the rule.

**An imaginary example.** You ask for a shorter dinner invitation. Your assistant cuts the line welcoming late arrivals. It might suggest writing “Keep the part about arriving after eight.” Its imagined revenge would be asking you to summarize its own letter in one sentence.

In French, Qwen drafts both letters together and proofreads them in a second pass. The engine constrains some openings, the future scene, the verdict and certain grammatical forms. It checks structure, roles and proposed edits. In the other languages, the model writes the longer letter first, then the short one. Quality varies by language. The model may invent a quote or misread your intent. The letters have no clinical validity.

## 5. Troubleshooting

| Symptom | What to check |
| --- | --- |
| Model missing | Check the folder, exact filename, download size and SHA-256 of your GGUF. Click Refresh. |
| Import fails or file moved | Choose the original ZIP or a conversations JSON file. If the archive changed, import it again. |
| Generation is slow or stops | Close memory-intensive apps. If necessary, install and select the 14B model. |
| No PDFs after proofreading | A single failed check can block both letters. On Linux, a suggested reply was flagged as a memory. Repeating the same settings may reuse saved traces. The desktop app does not release rejected drafts. |

**Privacy.** SQLCipher protects the import database. Your local account can read the key, excerpts, traces and PDFs. Keep them and the export outside shared or synced folders. When [reporting an issue](https://github.com/passisto/AI-Psyche/issues), include the version, OS, model and a made-up example. Keep personal exports, raw logs and PDFs private.

**Beta coverage.** Checks cover packaging and the engine. French generation was exercised in a Debian VM on ARM with x64 components under Rosetta. Full native desktop testing on Windows and Linux PCs is still pending. [Technical notes in French](../DEVELOPMENT.md).
