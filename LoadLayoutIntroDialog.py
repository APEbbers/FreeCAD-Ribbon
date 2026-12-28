# *************************************************************************
# *                                                                       *
# * Copyright (c) 2019-2024 Paul Ebbers                                   *
# *                                                                       *
# * This program is free software; you can redistribute it and/or modify  *
# * it under the terms of the GNU Lesser General Public License (LGPL)    *
# * as published by the Free Software Foundation; either version 3 of     *
# * the License, or (at your option) any later version.                   *
# * for detail see the LICENCE text file.                                 *
# *                                                                       *
# * This program is distributed in the hope that it will be useful,       *
# * but WITHOUT ANY WARRANTY; without even the implied warranty of        *
# * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the         *
# * GNU Library General Public License for more details.                  *
# *                                                                       *
# * You should have received a copy of the GNU Library General Public     *
# * License along with this program; if not, write to the Free Software   *
# * Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  *
# * USA                                                                   *
# *                                                                       *
# *************************************************************************
import FreeCAD as App
import FreeCADGui as Gui
import os

from PySide.QtCore import Qt, SIGNAL
from PySide.QtWidgets import (
    QTabWidget,
    QSlider,
    QSpinBox,
    QCheckBox,
    QComboBox,
    QLabel,
    QDialogButtonBox,
    QApplication,
    QPushButton,
    QDialog,
    QRadioButton,
)
from PySide.QtGui import QIcon, QPixmap
import sys
import subprocess
import Standard_Functions_Ribbon as StandardFunctions
from Parameters_Ribbon import Parameters, Settings
import FCBinding
import CacheFunctions

# Get the resources
ConfigDirectory = Parameters.CONFIG_DIR
pathIcons = Parameters.ICON_LOCATION
pathStylSheets = Parameters.STYLESHEET_LOCATION
pathUI = Parameters.UI_LOCATION
pathBackup = Parameters.BACKUP_LOCATION
sys.path.append(ConfigDirectory)
sys.path.append(pathIcons)
sys.path.append(pathStylSheets)
sys.path.append(pathUI)
sys.path.append(pathBackup)

# import graphical created Ui. (With QtDesigner or QtCreator)
import LayoutIntroDialog_ui

# Define the translation
translate = App.Qt.translate

mw = Gui.getMainWindow()

class LoadDialog(LayoutIntroDialog_ui.Ui_Form):

    def __init__(self, parent=None):
        # Makes "self.on_CreateBOM_clicked" listen to the changed control values instead initial values
        super(LoadDialog, self).__init__()

        # # this will create a Qt widget from our ui file
        self.form = Gui.PySideUic.loadUi(os.path.join(pathUI, "LayoutIntroDialog.ui"))

        # Make sure that the dialog stays on top
        session_id = ""
        try:
            session_id = subprocess.getoutput("env | grep -E -i 'x11|xorg|wayland'").split()[1].split("=")[1]
        except Exception:
            pass
        self.form.raise_()
        if session_id == "wayland":
            self.form.setParent(parent)
            self.form.setWindowFlag(Qt.WindowType.CustomizeWindowHint)
            self.form.setWindowFlags(Qt.WindowType.Tool| Qt.WindowType.Dialog)
        else:
            self.form.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
        self.form.setFocus(Qt.FocusReason.PopupFocusReason)
        
        # Set the window title
        self.form.setWindowTitle(translate("FreeCAD Ribbon", "Choose a layout"))

        # Get the style from the main window and use it for this form
        palette = mw.palette()
        self.form.setPalette(palette)
        Style = mw.style()
        self.form.setStyle(Style)
        
        # Connect the constrols
        self.form.Layout_1.clicked.connect(self.on_Layout_1_clicked)
        self.form.Layout_2.clicked.connect(self.on_Layout_2_clicked)
        self.form.Layout_3.clicked.connect(self.on_Layout_3_clicked)
        self.form.Layout_4.clicked.connect(self.on_Layout_4_clicked)
        self.form.CurrentLayout.clicked.connect(self.on_CurrentLayout_clicked)

        # Connect the Ok button
        def Ok():
            self.on_Ok_clicked()
        
        self.form.OkButton.clicked.connect(Ok)
        
        # Set the default layout pre-selected
        self.form.Layout_1.setChecked(True)
        
        # Enable the beta functions
        Parameters.BETA_FUNCTIONS_ENABLED = True
        Settings.SetBoolSetting("BetaFunctions", True)
        return


    def on_Layout_1_clicked(self):
        if self.form.Layout_1.isChecked():
            self.form.Layout_2.setChecked(False)
            self.form.Layout_3.setChecked(False)
            self.form.Layout_4.setChecked(False)
            self.form.CurrentLayout.setChecked(False)
        else:
            self.form.Layout_2.setChecked(True)
            self.form.Layout_3.setChecked(True)
            self.form.Layout_4.setChecked(True)
            self.form.CurrentLayout.setChecked(True)
        return
    
    def on_Layout_2_clicked(self):
        if self.form.Layout_2.isChecked():
            self.form.Layout_1.setChecked(False)
            self.form.Layout_3.setChecked(False)
            self.form.Layout_4.setChecked(False)
            self.form.CurrentLayout.setChecked(False)
        else:
            self.form.Layout_1.setChecked(True)
            self.form.Layout_3.setChecked(True)
            self.form.Layout_4.setChecked(True)
            self.form.CurrentLayout.setChecked(True)
        return
    
    def on_Layout_3_clicked(self):
        if self.form.Layout_3.isChecked():
            self.form.Layout_1.setChecked(False)
            self.form.Layout_2.setChecked(False)
            self.form.Layout_4.setChecked(False)
            self.form.CurrentLayout.setChecked(False)
        else:
            self.form.Layout_1.setChecked(True)
            self.form.Layout_2.setChecked(True)
            self.form.Layout_4.setChecked(True)
            self.form.CurrentLayout.setChecked(True)
        return
    
    def on_Layout_4_clicked(self):
        if self.form.Layout_4.isChecked():
            self.form.Layout_1.setChecked(False)
            self.form.Layout_2.setChecked(False)
            self.form.Layout_3.setChecked(False)
            self.form.CurrentLayout.setChecked(False)
        else:
            self.form.Layout_1.setChecked(True)
            self.form.Layout_2.setChecked(True)
            self.form.Layout_3.setChecked(True)
            self.form.CurrentLayout.setChecked(True)
        return
    
    def on_CurrentLayout_clicked(self):
        if self.form.CurrentLayout.isChecked():
            self.form.Layout_1.setChecked(False)
            self.form.Layout_2.setChecked(False)
            self.form.Layout_3.setChecked(False)
            self.form.Layout_4.setChecked(False)
        else:
            self.form.Layout_1.setChecked(True)
            self.form.Layout_2.setChecked(True)
            self.form.Layout_3.setChecked(True)
            self.form.Layout_4.setChecked(True)
        return
    
    def on_Ok_clicked(self):
        # Get the mainwindow, the ribbon and the title
        mw = Gui.getMainWindow()
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        
        # Write a setting to disable this log for the next time
        Settings.SetBoolSetting("LayoutIntro", False)
        
        # Save the currentLayout
        if self.form.CurrentLayout.isChecked() is False:
            RibbonBar.AddUserLayout(translate("FreeCAD Ribbon", "User Layout #1"))
        
        if self.form.Layout_1.isChecked():
            CacheFunctions.CheckDataFileVersion(False)
            RibbonBar.handleLayoutMenuAction("Default")
        if self.form.Layout_2.isChecked():
            CacheFunctions.CheckDataFileVersion(False)
            RibbonBar.handleLayoutMenuAction("LargeAndMedium")
        if self.form.Layout_2.isChecked():
            CacheFunctions.CheckDataFileVersion(False)
            RibbonBar.handleLayoutMenuAction("AllSmall")
        if self.form.Layout_2.isChecked():
            CacheFunctions.CheckDataFileVersion(False)
            RibbonBar.handleLayoutMenuAction("AllMedium")
                
        self.form.close()
        return

def main():
    # Get the form
    Dialog = LoadDialog().form
    # Show the form
    Dialog.show()

    return
