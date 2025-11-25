import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox

class DependencyScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dependencies Licenses & Version Collector")
        self.root.geometry("600x280")

        # State variables
        self.input_folder_path = tk.StringVar()
        self.licenses_json_path = tk.StringVar()

        # UI Layout
        self.create_widgets()

    def create_widgets(self):
        # 1. Folder Selection
        frame_folder = tk.Frame(self.root)
        frame_folder.pack(pady=10, fill=tk.X, padx=20)
        
        lbl_folder = tk.Label(frame_folder, text="Input Folder:", width=15, anchor='w')
        lbl_folder.pack(side=tk.LEFT)
        
        entry_folder = tk.Entry(frame_folder, textvariable=self.input_folder_path, width=50)
        entry_folder.pack(side=tk.LEFT, padx=5)
        
        btn_folder = tk.Button(frame_folder, text="Open Folder", command=self.browse_folder)
        btn_folder.pack(side=tk.LEFT)

        # 2. Licenses JSON Selection
        frame_json = tk.Frame(self.root)
        frame_json.pack(pady=10, fill=tk.X, padx=20)
        
        lbl_json = tk.Label(frame_json, text="Licenses JSON:", width=15, anchor='w')
        lbl_json.pack(side=tk.LEFT)
        
        entry_json = tk.Entry(frame_json, textvariable=self.licenses_json_path, width=50)
        entry_json.pack(side=tk.LEFT, padx=5)
        
        btn_json = tk.Button(frame_json, text="licenses.json", command=self.browse_json)
        btn_json.pack(side=tk.LEFT)

        # 3. Action Button
        frame_action = tk.Frame(self.root)
        frame_action.pack(pady=20)
        
        btn_run = tk.Button(frame_action, text="Start Scan & Export", command=self.run_process, bg="#DDDDDD", height=2, width=20)
        btn_run.pack()

        # Status Label
        self.status_label = tk.Label(self.root, text="Ready", fg="blue")
        self.status_label.pack(side=tk.BOTTOM, pady=5)

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.input_folder_path.set(folder_selected)

    def browse_json(self):
        file_selected = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if file_selected:
            self.licenses_json_path.set(file_selected)

    def run_process(self):
        folder = self.input_folder_path.get()
        json_file = self.licenses_json_path.get()

        if not folder or not os.path.exists(folder):
            messagebox.showerror("Error", "Please select a valid input folder.")
            return
        if not json_file or not os.path.exists(json_file):
            messagebox.showerror("Error", "Please select a valid licenses.json file.")
            return

        self.status_label.config(text="Scanning... Please wait.")
        self.root.update()

        try:
            self.process_dependencies(folder, json_file)
            messagebox.showinfo("Success", "Report exported to dependencies_report.txt")
            self.status_label.config(text="Done.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_label.config(text="Error occurred.")

    def process_dependencies(self, folder_path, json_path):
        # Load Licenses
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                licenses_data = json.load(f)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format in licenses.json")

        # --- PREPARE DATA ---
        # Dictionary to hold results: { "dep_name": { "info": dep_obj, "locations": set() } }
        findings = {}
        for dep in licenses_data:
            # Handle the specific Key format "Name" (Capital N) provided in your file
            # We also check for lowercase 'name' just in case.
            dep_name = dep.get('Name') or dep.get('name')
            
            if dep_name:
                findings[dep_name] = {
                    'info': dep,
                    'locations': set()
                }

        # Target extensions for Step 3
        target_extensions = ('.h', '.cpp', '.csproj')
        # Specific files for Step 3
        target_files = {'pow.xml', 'pom.xml', 'package.json', 'package-lock.json', 'build.xml'}

        # --- START SCANNING ---
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                file_path = os.path.join(root, filename)
                
                # --- Step 2: Check Filename Match ---
                # Check if the filename itself is one of the dependencies (e.g., "boost", "openssl")
                if filename in findings:
                    findings[filename]['locations'].add(file_path)

                # --- Step 3: Check Content Match ---
                is_target_ext = filename.endswith(target_extensions)
                is_target_file = filename in target_files
                
                if is_target_ext or is_target_file:
                    try:
                        # Use errors='ignore' to safely skip binary chars if any appear
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            for line in f:
                                # Optimization: Skip empty lines
                                if not line.strip():
                                    continue
                                
                                # Check every dependency name against this line
                                for dep_name in findings:
                                    if dep_name in line:
                                        findings[dep_name]['locations'].add(file_path)
                    except Exception as e:
                        print(f"Skipping file due to read error: {file_path} ({e})")

        # --- Step 4: Export Report ---
        output_file = "dependencies_report.txt"
        with open(output_file, 'w', encoding='utf-8') as report:
            # Iterate over the findings
            for dep_name, data in findings.items():
                locations = data['locations']
                
                # Only write to report if the dependency was actually found
                if locations: 
                    info = data['info']
                    version = info.get('version', 'N/A')
                    license_type = info.get('license', 'N/A')
                    
                    # Format as requested: -Name(version)[license]
                    header = f"-{dep_name}({version})[{license_type}]"
                    report.write(header + "\n")
                    
                    # Sort locations for cleaner output
                    sorted_locs = sorted(list(locations))
                    for loc in sorted_locs:
                        # Format as requested: ├─Path
                        report.write(f" ├─{loc}\n")
                    
                    report.write("\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = DependencyScannerApp(root)
    root.mainloop()