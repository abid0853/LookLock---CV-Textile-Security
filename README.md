🔐 LookLock: Vision-Based Frictionless Retail Security
Replacing physical security pins with Intelligent Computer Vision. > Built for the [Insert Hackathon Name] Hackathon.

⚠️ The Industry Problem
Traditional retail loss-prevention relies on plastic EAS (Electronic Article Surveillance) hard tags. These have critical flaws:

The "Silk Paradox" (Asset Damage): Security pins puncture and ruin delicate, high-value fabrics like Silk, Chiffon, and Leather.

The "Booster Bag" Hack: Professional shoplifters use foil-lined bags that block RF sensor signals. Physical gates fail 100% of the time against this.

Internal Theft (Sweethearting): Cashiers can remove tags for friends without scanning items. Physical tags leave no digital audit trail.

Checkout Friction: Detaching hard-tags takes 5–10 seconds per item, creating massive queues during festive sales.

💡 The Solution: LookLock
LookLock is a Zero-Touch, Vision-First Security Layer. It uses AI to digitally "tag" customers and their apparel upon entry, tracking them through the store. By integrating with the Point of Sale (POS) system, it visually verifies if an exiting customer is authorized to leave with their current items.

Key Features
🎯 Precision Human-Locking: Uses Face-Anchored Detection (OpenCV) paired with Body Detection (YOLOv8) to actively ignore background noise like walls, chairs, and displays.

🎨 Lighting-Invariant Logic: Utilizes HSV Hue-Space Analysis instead of RGB to track the chromatic identity of fabrics, ensuring accuracy even in changing store lighting or shadows.

🛡️ Foil-Proof Volumetric Analysis: Detects the physical bulk of concealed items. A foil bag might hide a radio signal, but it cannot hide its shape from our camera.

🤝 The "POS Handshake": Integrates directly with billing. If a person exits with a new item that wasn't digitally cleared at the counter, it triggers an instant alarm.

⚡ Ultra-Low Latency: Features a custom Threaded Camera class to process high-resolution IP Webcam streams with zero buffer-lag.

⚙️ Technical Architecture
Face Engine: OpenCV HaarCascades (Identifies the anchor point / human presence).

Body Engine: Ultralytics YOLOv8 Nano (Isolates the torso and clothing).

Feature Extraction: OpenCV Math transforms the bounding box into HSV space to extract a stable color signature and measures pixel-width for volumetric changes.

Logic Core: State-management algorithm that compares Entry_Data vs Exit_Data against POS_Status.

🚀 Installation & Setup
1. Clone the repository:

Bash
git clone https://github.com/yourusername/LookLock---CV-Textile-Security.git
cd LookLock
2. Install dependencies:

Bash
pip install opencv-python ultralytics numpy
3. Configure Camera:

Download the IP Webcam app on your Android phone.

Connect your phone to your PC via USB and enable USB Tethering (for zero-latency offline processing).

Start the IP Webcam server and note the IPv4 URL.

Open LookLock_UltraFast.py and update line 10:

Python
CAMERA_URL = "http://YOUR_IP_ADDRESS:8080/video" 
4. Run the system:

Bash
python LookLock_UltraFast.py
🎮 How to Demo (Usage)
The screen is divided into an ENTRY (Left) and EXIT (Right) zone.

Normal Entry: Walk into the Left Zone. The system will lock onto your face and extract your clothing's Hue. (Box turns Cyan).

Authorized Exit: Walk to the Right Zone. If your clothing matches the entry log, you are verified. (Box turns Green).

Theft Simulation: Go back to the Entry. Put on a jacket or hold a bag. Walk to the Exit. The system detects a visual/volumetric anomaly. (Box turns Red + Alarm sounds).

POS Integration Simulation: Put on a jacket. Press the B key on your keyboard to simulate the cashier scanning the item. Walk to the Exit. The system recognizes the transaction and authorizes the exit. (Box turns Green).

Press Q to quit the application.
