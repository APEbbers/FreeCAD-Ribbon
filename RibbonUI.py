# *************************************************************************
# *                                                                       *
# * Copyright (c) 2019-2024 Hakan Seven, Geolta, Paul Ebbers              *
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

# Script for creating the command for FreeCAD

# FreeCAD init script of the Work Features module
import FreeCAD as App
import FreeCADGui as Gui

# Define the translation
translate = App.Qt.translate


class RibbonApplicationMenu_Class:
    def GetResources(self):
        return {
            "Pixmap": "",  # the name of a svg file available in the resources
            "Accel": "Alt+A",
            "MenuText": "Ribbon Application Menu",
            "ToolTip": "Shows the ribbon menu",
        }

    def Activated(self):
        from PySide.QtWidgets import QDockWidget
        from FCBinding import ModernMenu

        # Get the main window of FreeCAD
        mw = Gui.getMainWindow()

        DockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
        Ribbon = DockWidget.findChildren(ModernMenu, "Ribbon")[0]
        Ribbon.applicationOptionButton().animateClick()
        return


class RibbonLayout_Class:
    def GetResources(self):
        return {
            "Pixmap": "applications-accessories",
            "Accel": "Alt+L",
            "MenuText": "Ribbon Customize",
            "ToolTip": "Design the ribbon to your preference",
        }

    def Activated(self):
        from PySide.QtWidgets import QDockWidget
        from FCBinding import ModernMenu

        # Get the main window of FreeCAD
        mw = Gui.getMainWindow()

        DockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
        Ribbon = DockWidget.findChildren(ModernMenu, "Ribbon")[0]
        if Ribbon.BetaFunctionsEnabled:
            Ribbon.handleContextMenuAction("Start")
        else:
            Ribbon.loadDesignMenu()
        return


class RibbonPreferences_Class:
    def GetResources(self):
        return {
            "Pixmap": "preferences-system",
            "Accel": "Alt+P",
            "MenuText": "Ribbon Preferences",
            "ToolTip": "Set preferences for the Ribbon UI",
        }

    def Activated(self):
        from PySide.QtWidgets import QDockWidget
        from FCBinding import ModernMenu

        # Get the main window of FreeCAD
        mw = Gui.getMainWindow()

        DockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
        Ribbon = DockWidget.findChildren(ModernMenu, "Ribbon")[0]
        Ribbon.loadSettingsMenu()
        return


class RibbonPin_Class:
    def GetResources(self):
        import StyleMapping_Ribbon
        pixmap = "./Resources/icons/pin-icon-default.svg"
        if StyleMapping_Ribbon.darkMode:
            pixmap = "./Resources/icons/pin-icon-default_white.svg"
        
        return {
            "Pixmap": pixmap,
            "Accel": "Alt+T",
            "MenuText": "Pin Button",
            "ToolTip": "Click to toggle the autohide function on or off",
        }

    def Activated(self):
        from PySide.QtWidgets import QDockWidget, QToolButton
        from FCBinding import ModernMenu

        # Get the main window of FreeCAD
        mw = Gui.getMainWindow()

        DockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
        Ribbon = DockWidget.findChildren(ModernMenu, "Ribbon")[0]
        RightToolbar = Ribbon.currentCategory()
        PinButton = RightToolbar.findChildren(QToolButton, "pinButton")
        PinButton[0].animateClick()
        return


class MenuBar_Class:
    def GetResources(self):
        return {
            "Pixmap": "",
            "Accel": "Shift+M",
            "MenuText": "Toggle Menubar",
            "ToolTip": "Click to show or hide the menubar",
        }

    def Activated(self):
        # Get the main window of FreeCAD
        mw = Gui.getMainWindow()

        mb = mw.menuBar()
        if mb.isVisible():
            mb.hide()
            return
        if mb.isVisible() is False:
            mb.show()
            return        
        return


Gui.addCommand("Ribbon_Menu", RibbonApplicationMenu_Class())
Gui.addCommand("Ribbon_Layout", RibbonLayout_Class())
Gui.addCommand("Ribbon_Preferences", RibbonPreferences_Class())
try: 
    import  PySide6
    Gui.addCommand("Ribbon_Pin", RibbonPin_Class())
    Gui.addCommand("Ribbon_Menubar", MenuBar_Class())
except Exception:
    pass
