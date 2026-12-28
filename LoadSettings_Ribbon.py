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
import FreeCAD as App
import FreeCADGui as Gui
import os

from PySide.QtCore import Qt, SIGNAL, QSize, Signal, QObject, QEvent, QPoint, QEventLoop
from PySide.QtWidgets import (
    QTabWidget,
    QSlider,
    QSpinBox,
    QCheckBox,
    QComboBox,
    QLabel,
    QTabWidget,
    QSizePolicy,
    QDockWidget,
    QPushButton,
    QLineEdit,
    QWidget,
    QGroupBox,
    QMenu,
    QApplication,
    QMainWindow,
    QLayout,
)
from PySide.QtGui import QIcon, QPixmap, QColor, QBrush, QPaintEvent, QPen, QPainter

import sys
import StyleMapping_Ribbon
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import QScopedCursorOverride
import Parameters_Ribbon
from Parameters_Ribbon import DefaultSettings
from Parameters_Ribbon import Parameters
import webbrowser
import FCBinding
import subprocess

# Get the resources
ConfigDirectory = Parameters.CONFIG_DIR
pathIcons = Parameters.ICON_LOCATION
pathStylSheets = Parameters.STYLESHEET_LOCATION
pathUI = Parameters.UI_LOCATION
pathScripts = os.path.join(ConfigDirectory, "Scripts")
pathPackages = os.path.join(os.path.dirname(__file__), "Resources", "packages")
pathBackup = Parameters.BACKUP_LOCATION
sys.path.append(ConfigDirectory)
sys.path.append(pathIcons)
sys.path.append(pathStylSheets)
sys.path.append(pathUI)
sys.path.append(pathPackages)
sys.path.append(pathBackup)

# import graphical created Ui. (With QtDesigner or QtCreator)
import Settings_ui as Settings_ui

# Get the main window of FreeCAD
mw: QMainWindow = Gui.getMainWindow()

# Define the translation
translate = App.Qt.translate


class LoadDialog(Settings_ui.Ui_Settings, QObject):
    # Store the current values before change
    OriginalValues = {
        "Docked_Dialogs": Parameters.DOCKED_DIALOGS,
        "BackupEnabled": Parameters.ENABLE_BACKUP,
        "BackupFolder": Parameters.BACKUP_LOCATION,
        "TabBar_Style": Parameters.TABBAR_STYLE,
        "Toolbar_Position": Parameters.TOOLBAR_POSITION,
        "HidePanelTitles": Parameters.HIDE_PANEL_TITLES,
        "Hide_Titlebar_FC": Parameters.HIDE_TITLEBAR_FC,
        "IconSize_Small": Parameters.ICON_SIZE_SMALL,
        "IconSize_Medium": Parameters.ICON_SIZE_MEDIUM,
        "IconSize_Large": Parameters.ICON_SIZE_LARGE,
        "ApplicationButtonSize": Parameters.APP_ICON_SIZE,
        "QuickAccessButtonSize": Parameters.QUICK_ICON_SIZE,
        "RightToolbarButtonSize": Parameters.RIGHT_ICON_SIZE,
        "TabBarSize": Parameters.TABBAR_SIZE,
        "Stylesheet": Parameters.STYLESHEET,
        "Link_IconSizes": Parameters.LINK_ICON_SIZES,
        "ShowIconText_Small": Parameters.SHOW_ICON_TEXT_SMALL,
        "ShowIconText_Medium": Parameters.SHOW_ICON_TEXT_MEDIUM,
        "ShowIconText_Large": Parameters.SHOW_ICON_TEXT_LARGE,
        "MaxColumnsPerPanel": Parameters.MAX_COLUMN_PANELS,
        "DebugMode": Parameters.DEBUG_MODE,
        "ShowOnHover": Parameters.SHOW_ON_HOVER,
        "TabBar_Scroll": Parameters.TABBAR_SCROLLSPEED,
        "Ribbon_Scroll": Parameters.RIBBON_SCROLLSPEED,
        "TabBar_Click": Parameters.TABBAR_CLICKSPEED,
        "Ribbon_Click": Parameters.RIBBON_CLICKSPEED,
        "Preferred_view": Parameters.PREFERRED_VIEW,
        "UseToolsPanel": Parameters.USE_TOOLSPANEL,
        "WrapText_Large": Parameters.WRAPTEXT_LARGE,
        "WrapText_Medium": Parameters.WRAPTEXT_LARGE,
        # "UseOverlay": Parameters.USE_OVERLAY,
        # "UseFCOverlay": Parameters.USE_FC_OVERLAY,
        "OverlayState": Parameters.OVERLAYSTATE,
        "HideMenuIcon": Parameters.HIDE_MENU_ICON,
        "Enable_Tab_Scroll_Icon": Parameters.ENABLE_TAB_SCROLL_ICON,
        "Enable_Ribbon_Scroll_Icon": Parameters.ENABLE_RIBBON_SCROLL_ICON,
        "Enable_MoreCommands_Icon": Parameters.ENABLE_MORE_COMMANDS_ICON,
        "Enable_pinButton_Icon": Parameters.ENABLE_PINBUTTON_ICON,
        "EnableBorderColor": Parameters.ENABLE_BORDER_COLOR,
        "EnableBackGroundColor": Parameters.ENABLE_BACKGROUND_COLOR,
        "EnableBackGroundColor_Hover": Parameters.ENABLE_BACKGROUND_COLOR_HOVER,
        "EnableBackGroundColor_App": Parameters.ENABLE_BACKGROUND_COLOR_APP,
        "EnableBackGroundColor_Tab": Parameters.ENABLE_BACKGROUND_COLOR_TAB,
        "EnableBackGroundColor_TitleBar": Parameters.ENABLE_BACKGROUND_COLOR_TITLEBAR,
        "EnableTextColor": Parameters.ENABLE_TEXT_COLOR,
        # "BorderTransparant": Parameters.BORDER_TRANSPARANT,
        "Color_Borders": Parameters.COLOR_BORDERS,
        "Color_Background": Parameters.COLOR_BACKGROUND,
        "Color_Background_Hover": Parameters.COLOR_BACKGROUND_HOVER,
        "Color_Background_App": Parameters.COLOR_APPLICATION_BUTTON_BACKGROUND,
        "Color_Background_Tabs": Parameters.COLOR_BACKGROUND_TABS,
        "Color_Background_TitleBar": Parameters.COLOR_BACKGROUND_TITLEBAR,
        "Color_Font": Parameters.COLOR_FONT,
        "Shortcut_Application": Parameters.SHORTCUT_APPLICATION,
        "FontSize_Menus": Parameters.FONTSIZE_MENUS,
        "FontSize_Buttons": Parameters.FONTSIZE_BUTTONS,
        "FontSize_Tabs": Parameters.FONTSIZE_TABS,
        "FontSize_Panels": Parameters.FONTSIZE_PANELS,
        "SizeFactor": Parameters.SIZE_FACTOR,
        "PanelHeightOffset": Parameters.PANEL_HEIGHT_OFFSET,
        "RibbonHeightOffset": Parameters.RIBBON_HEIGHT_OFFSET,
        "RibbonMinimumHeight": Parameters.RIBBON_MINIMUM_HEIGHT,
        "ButtonSpacing": Parameters.BUTTON_SPACING,
    }

    # Store the current values before change
    ValuesToUpdate = {
        "Docked_Dialogs": Parameters.DOCKED_DIALOGS,
        "BackupEnabled": Parameters.ENABLE_BACKUP,
        "BackupFolder": Parameters.BACKUP_LOCATION,
        "TabBar_Style": Parameters.TABBAR_STYLE,
        "Toolbar_Position": Parameters.TOOLBAR_POSITION,
        "HidePanelTitles": Parameters.HIDE_PANEL_TITLES,
        "Hide_Titlebar_FC": Parameters.HIDE_TITLEBAR_FC,
        "Link_IconSizes": Parameters.LINK_ICON_SIZES,
        "IconSize_Small": Parameters.ICON_SIZE_SMALL,
        "IconSize_Medium": Parameters.ICON_SIZE_MEDIUM,
        "IconSize_Large": Parameters.ICON_SIZE_LARGE,
        "ApplicationButtonSize": Parameters.APP_ICON_SIZE,
        "QuickAccessButtonSize": Parameters.QUICK_ICON_SIZE,
        "RightToolbarButtonSize": Parameters.RIGHT_ICON_SIZE,
        "TabBarSize": Parameters.TABBAR_SIZE,
        "Stylesheet": Parameters.STYLESHEET,
        "ShowIconText_Small": Parameters.SHOW_ICON_TEXT_SMALL,
        "ShowIconText_Medium": Parameters.SHOW_ICON_TEXT_MEDIUM,
        "ShowIconText_Large": Parameters.SHOW_ICON_TEXT_LARGE,
        "MaxColumnsPerPanel": Parameters.MAX_COLUMN_PANELS,
        "DebugMode": Parameters.DEBUG_MODE,
        "ShowOnHover": Parameters.SHOW_ON_HOVER,
        "TabBar_Scroll": Parameters.TABBAR_SCROLLSPEED,
        "Ribbon_Scroll": Parameters.RIBBON_SCROLLSPEED,
        "TabBar_Click": Parameters.TABBAR_CLICKSPEED,
        "Ribbon_Click": Parameters.RIBBON_CLICKSPEED,
        "Preferred_view": Parameters.PREFERRED_VIEW,
        "UseToolsPanel": Parameters.USE_TOOLSPANEL,
        "WrapText_Medium": Parameters.WRAPTEXT_LARGE,
        "WrapText_Large": Parameters.WRAPTEXT_LARGE,
        # "UseOverlay": Parameters.USE_OVERLAY,
        # "UseFCOverlay": Parameters.USE_FC_OVERLAY,
        "OverlayState": Parameters.OVERLAYSTATE,
        "HideMenuIcon": Parameters.HIDE_MENU_ICON,
        "Enable_Tab_Scroll_Icon": Parameters.ENABLE_TAB_SCROLL_ICON,
        "Enable_Ribbon_Scroll_Icon": Parameters.ENABLE_RIBBON_SCROLL_ICON,
        "Enable_MoreCommands_Icon": Parameters.ENABLE_MORE_COMMANDS_ICON,
        "Enable_pinButton_Icon": Parameters.ENABLE_PINBUTTON_ICON,
        "EnableBorderColor": Parameters.ENABLE_BORDER_COLOR,
        "EnableBackGroundColor": Parameters.ENABLE_BACKGROUND_COLOR,
        "EnableBackGroundColor_Hover": Parameters.ENABLE_BACKGROUND_COLOR_HOVER,
        "EnableBackGroundColor_App": Parameters.ENABLE_BACKGROUND_COLOR_APP,
        "EnableBackGroundColor_Tab": Parameters.ENABLE_BACKGROUND_COLOR_TAB,
        "EnableBackGroundColor_TitleBar": Parameters.ENABLE_BACKGROUND_COLOR_TITLEBAR,
        "EnableTextColor": Parameters.ENABLE_TEXT_COLOR,
        # "BorderTransparant": Parameters.BORDER_TRANSPARANT,
        "Color_Borders": Parameters.COLOR_BORDERS,
        "Color_Background": Parameters.COLOR_BACKGROUND,
        "Color_Background_Hover": Parameters.COLOR_BACKGROUND_HOVER,
        "Color_Background_App": Parameters.COLOR_APPLICATION_BUTTON_BACKGROUND,
        "Color_Background_Tabs": Parameters.COLOR_BACKGROUND_TABS,
        "Color_Background_TitleBar": Parameters.COLOR_BACKGROUND_TITLEBAR,
        "Color_Font": Parameters.COLOR_FONT,
        "Shortcut_Application": Parameters.SHORTCUT_APPLICATION,
        "FontSize_Menus": Parameters.FONTSIZE_MENUS,
        "FontSize_Buttons": Parameters.FONTSIZE_BUTTONS,
        "FontSize_Tabs": Parameters.FONTSIZE_TABS,
        "FontSize_Panels": Parameters.FONTSIZE_PANELS,
        "SizeFactor": Parameters.SIZE_FACTOR,
        "PanelHeightOffset": Parameters.PANEL_HEIGHT_OFFSET,
        "RibbonHeightOffset": Parameters.RIBBON_HEIGHT_OFFSET,
        "RibbonMinimumHeight": Parameters.RIBBON_MINIMUM_HEIGHT,
        "ButtonSpacing": Parameters.BUTTON_SPACING,
    }

    settingChanged = False

    ReproAdress: str = ""

    # Create a signal to emit the closeEvent to FCBinding
    closeSignal = Signal()

    def __init__(self, parent=None):
        # Makes "self.on_CreateBOM_clicked" listen to the changed control values instead initial values
        super(LoadDialog, self).__init__()
        
        # Set the wait cursor
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        QApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents)

        # # this will create a Qt widget from our ui file
        self.form = Gui.PySideUic.loadUi(os.path.join(pathUI, "Settings.ui"))
        self.form.setObjectName("SettingsDialog")

        # Getthe main window
        mw = Gui.getMainWindow()

        # Install an event filter to catch events from the main window and act on it.
        self.form.installEventFilter(EventInspector_Ribbon_3(self.form))
        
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

        # Get the style from the main window and use it for this form
        palette = mw.palette()
        self.form.setPalette(palette)
        Style = mw.style()
        self.form.setStyle(Style)

        # Get the address of the repository address
        PackageXML = os.path.join(os.path.dirname(__file__), "package.xml")
        self.ReproAdress = StandardFunctions.ReturnXML_Value(
            PackageXML, "url", "type", "repository"
        )

        # Set the size of the window to the previous state
        #
        # Get the previous values
        LayoutDialog_Height = Parameters_Ribbon.Settings.GetIntSetting(
            "SettingsDialog_Height"
        )
        if LayoutDialog_Height == 0 or LayoutDialog_Height is None:
            LayoutDialog_Height = 730
        LayoutDialog_Width = Parameters_Ribbon.Settings.GetIntSetting(
            "SettingsDialog_Width"
        )
        if LayoutDialog_Width == 0 or LayoutDialog_Height is None:
            LayoutDialog_Width = 800
        # set a fixed size to force the form in to shape
        self.form.setFixedSize(LayoutDialog_Width, LayoutDialog_Height)
        # Set the size policy to fixed
        self.form.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        # Set a minimum and maximum size
        self.form.setMinimumSize(600, 600)
        self.form.setMaximumSize(120000, 120000)
        # change the sizepolicy to preferred, to allow stretching
        self.form.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred
        )
     
        # Set the limits for the spinboxes
        self.form.IconSize_Small.setRange(16, 36)
        self.form.IconSize_Medium.setRange(12, 48)
        if (Parameters.ICON_SIZE_SMALL * 3 >= Parameters.ICON_SIZE_MEDIUM * 2):
            max = Parameters.ICON_SIZE_SMALL * 3 + Parameters.BUTTON_SPACING*2
            self.form.IconSize_Large.setRange(24, max)
        if (Parameters.ICON_SIZE_MEDIUM * 2 > Parameters.ICON_SIZE_SMALL * 3):
            max = Parameters.ICON_SIZE_MEDIUM * 2 + Parameters.BUTTON_SPACING
            self.form.IconSize_Large.setRange(24, max)
        self.form.IconSize_QuickAccessButton.setRange(8, 36)
        self.form.TextSize_Menus.setRange(8, 24)
        self.form.TextSize_Buttons.setRange(8, 24)
        self.form.TextSize_Tabs.setRange(8, 24)
        self.form.TextSize_Panels.setRange(8, 24)
        # Remove tabbar click settings for the time being
        self.form.label_15.setHidden(True)
        self.form.label_15.setDisabled(True)
        self.form.ScrollClicks_TabBar.setHidden(True)
        self.form.ScrollClicks_TabBar.setDisabled(True)
        # Currently, FC is not remebering the Overlay state properly,
        # Remove the last index for now
        self.form.OverlayState.removeItem(2)
        # Disable and hide the controls for the old application button
        self.form.label_5.setDisabled(True)
        self.form.label_5.setHidden(True)
        self.form.IconSize_ApplicationButton.setDisabled(True)
        self.form.IconSize_ApplicationButton.setHidden(True)
        # Disable and hide the controls for the QuickButton size
        self.form.label_21.setDisabled(True)
        self.form.label_21.setHidden(True)
        self.form.IconSize_QuickAccessButton.setDisabled(True)
        self.form.IconSize_QuickAccessButton.setHidden(True)
        # Disable and hide the controls for the tabbar size
        self.form.label_23.setDisabled(True)
        self.form.label_23.setHidden(True)
        self.form.TabbarHeight.setDisabled(True)
        self.form.TabbarHeight.setHidden(True)
        # Disable and hide the controls for the right toolbar control size
        self.form.label_22.setDisabled(True)
        self.form.label_22.setHidden(True)
        self.form.IconSize_rightToolbarButton.setDisabled(True)
        self.form.IconSize_rightToolbarButton.setHidden(True)        
        # Hide button size factor. It is not needed right now
        self.form.ButtonSizeFactor.setHidden(True)
        self.form.ButtonSizeFactor.setDisabled(True)
        self.form.label_38.setHidden(True)
        self.form.label_38.setDisabled(True)
        # Disable and hide the controls for the panelheight offset
        self.form.label_40.setDisabled(True)
        self.form.label_40.setHidden(True)
        self.form.label_44.setDisabled(True)
        self.form.label_44.setHidden(True)
        self.form.PanelHeightOffset.setDisabled(True)
        self.form.PanelHeightOffset.setHidden(True)
        # Disable the Border transparant setting
        self.form.BorderTransparant.setDisabled(True)
        self.form.BorderTransparant.setHidden(True)
        # Disable the border color controls
        self.form.EnableBorderColor.setDisabled(True)
        self.form.EnableBorderColor.setHidden(True)
        self.form.label_6.setDisabled(True)
        self.form.label_6.setHidden(True)
        self.form.Color_Borders.setDisabled(True)
        self.form.Color_Borders.setHidden(True)

        # region - load all settings
        #
        # General
        self.form.LoadDialogs.setChecked(Parameters.DOCKED_DIALOGS)
        self.form.EnableBackup.setChecked(Parameters.ENABLE_BACKUP)
        self.form.label_4.setText(Parameters.BACKUP_LOCATION)
        self.form.TabbarStyle.setCurrentIndex(Parameters.TABBAR_STYLE)
        self.form.ToolbarPositions.setCurrentIndex(Parameters.TOOLBAR_POSITION)
        if Parameters.HIDE_PANEL_TITLES is True or Parameters.HIDE_PANEL_TITLES is None:            
            self.form.HidePanelTitles.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.HidePanelTitles.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.HIDE_TITLEBAR_FC is True or Parameters.HIDE_TITLEBAR_FC is None:
            self.form.HideTitleBarFC.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.HideTitleBarFC.setCheckState(Qt.CheckState.Unchecked)
        
        self.form.IconSize_Small.setValue(Parameters.ICON_SIZE_SMALL)
        self.form.IconSize_Medium.setValue(Parameters.ICON_SIZE_MEDIUM)
        self.form.IconSize_Large.setValue(Parameters.ICON_SIZE_LARGE)
        if Parameters.LINK_ICON_SIZES is True:
            self.form.LinkIconSizes.setCheckState(Qt.CheckState.Checked)
            self.form.IconSize_Medium.setValue(Parameters.ICON_SIZE_SMALL * 1.5)
            self.form.IconSize_Large.setValue(Parameters.ICON_SIZE_SMALL * 3)
            # Disable the controls
            self.form.IconSize_Medium.setDisabled(True)
            self.form.IconSize_Large.setDisabled(True)
            self.form.IconSize_QuickAccessButton.setDisabled(True)
            self.form.PanelHeightOffset.setDisabled(True)
            self.form.IconSize_QuickAccessButton.setValue(Parameters.ICON_SIZE_SMALL)
            self.form.PanelHeightOffset.setValue(Parameters.ICON_SIZE_SMALL)
            self.form.TabbarHeight.setValue(Parameters.ICON_SIZE_SMALL)
        else:
            self.form.LinkIconSizes.setCheckState(Qt.CheckState.Unchecked)
            self.form.IconSize_ApplicationButton.setValue(Parameters.APP_ICON_SIZE)
            self.form.IconSize_QuickAccessButton.setValue(Parameters.QUICK_ICON_SIZE)
            self.form.IconSize_rightToolbarButton.setValue(
                Parameters.RIGHT_ICON_SIZE
            )
            Parameters.TABBAR_SIZE = Parameters.QUICK_ICON_SIZE
            self.form.TabbarHeight.setValue(Parameters.TABBAR_SIZE)

        self.form.TextSize_Menus.setValue(Parameters.FONTSIZE_MENUS)
        self.form.TextSize_Buttons.setValue(Parameters.FONTSIZE_BUTTONS)
        self.form.TextSize_Tabs.setValue(Parameters.FONTSIZE_TABS)
        self.form.TextSize_Panels.setValue(Parameters.FONTSIZE_PANELS)
        
        self.form.RibbonHeightOffset.setValue(Parameters.RIBBON_HEIGHT_OFFSET)
        self.form.PanelHeightOffset.setValue(Parameters.PANEL_HEIGHT_OFFSET)
        self.form.ButtonSizeFactor.setValue(Parameters.SIZE_FACTOR)
        self.form.MinimumRibbonHeight.setValue(Parameters.RIBBON_MINIMUM_HEIGHT)
        self.form.ButtonSpacing.setValue(Parameters.BUTTON_SPACING + 3)

        self.form.label_7.setText(Parameters.STYLESHEET)
        if Parameters.SHOW_ICON_TEXT_SMALL is True:
            self.form.ShowText_Small.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.ShowText_Small.setCheckState(Qt.CheckState.Unchecked)

        if Parameters.SHOW_ICON_TEXT_MEDIUM is True:
            self.form.ShowText_Medium.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.ShowText_Medium.setCheckState(Qt.CheckState.Unchecked)

        if Parameters.SHOW_ICON_TEXT_LARGE is True:
            self.form.ShowText_Large.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.ShowText_Large.setCheckState(Qt.CheckState.Unchecked)

        if Parameters.WRAPTEXT_MEDIUM is True:
            self.form.EnableWrap_Medium.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableWrap_Medium.setCheckState(Qt.CheckState.Unchecked)

        if Parameters.WRAPTEXT_LARGE is True:
            self.form.EnableWrap_Large.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableWrap_Large.setCheckState(Qt.CheckState.Unchecked)

        self.form.MaxPanelColumn.setValue(Parameters.MAX_COLUMN_PANELS)
        if Parameters.DEBUG_MODE is True:
            self.form.DebugMode.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.DebugMode.setCheckState(Qt.CheckState.Unchecked)

        # Navigation settings
        if Parameters.SHOW_ON_HOVER is True:
            self.form.EnableEnterEvent.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableEnterEvent.setCheckState(Qt.CheckState.Unchecked)

        self.form.ScrollSpeed_TabBar.setValue(Parameters.TABBAR_SCROLLSPEED)
        self.form.ScrollSpeed_Ribbon.setValue(Parameters.RIBBON_SCROLLSPEED)
        self.form.ScrollClicks_TabBar.setValue(Parameters.TABBAR_CLICKSPEED)
        self.form.ScrollClicks_Ribbon.setValue(Parameters.RIBBON_CLICKSPEED)

        # Miscellaneous
        self.form.PreferedViewPanel.setCurrentIndex(Parameters.PREFERRED_VIEW)
        if Parameters.USE_TOOLSPANEL is True:
            self.form.EnableToolsPanel.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableToolsPanel.setCheckState(Qt.CheckState.Unchecked)

        self.form.OverlayState.setCurrentIndex(Parameters.OVERLAYSTATE)

        if Parameters.USE_OVERLAY is True:
            # Disable the texts because they are not compatible with FreeCAD's overlay
            self.form.ShowText_Small.setDisabled(True)
            self.form.ShowText_Medium.setDisabled(True)
            self.form.ShowText_Large.setDisabled(True)
            self.form.EnableWrap_Medium.setDisabled(True)
            self.form.EnableWrap_Large.setDisabled(True)

        if Parameters.ENABLE_BACKGROUND_COLOR is True:
            self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Unchecked)

        # Set the color and icon buttons
        if Parameters.HIDE_MENU_ICON is True:
            self.form.HideMenuIcon.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.HideMenuIcon.setCheckState(Qt.CheckState.Unchecked)
        
        if Parameters.ENABLE_TAB_SCROLL_ICON is True:
            self.form.Enable_Tab_Scroll_Icon.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.Enable_Tab_Scroll_Icon.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_RIBBON_SCROLL_ICON is True:
            self.form.Enable_Ribbon_Scroll_Icon.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.Enable_Ribbon_Scroll_Icon.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_MORE_COMMANDS_ICON is True:
            self.form.Enable_MoreCommands_Icon.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.Enable_MoreCommands_Icon.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_PINBUTTON_ICON is True:
            self.form.Enable_pinButton_Icon.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.Enable_pinButton_Icon.setCheckState(Qt.CheckState.Unchecked)

        self.form.Tab_Scroll_Left.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollLeftButton_Tab", True)
        )
        self.form.Tab_Scroll_Left.setIconSize(
            QSize(
                self.form.Tab_Scroll_Left.width() - 6,
                self.form.Tab_Scroll_Left.height() - 6,
            )
        )

        self.form.Tab_Scroll_Right.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollRightButton_Tab", True)
        )
        self.form.Tab_Scroll_Right.setIconSize(
            QSize(
                self.form.Tab_Scroll_Right.width() - 6,
                self.form.Tab_Scroll_Right.height() - 6,
            )
        )

        self.form.Ribbon_Scroll_Left.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollLeftButton_Category", True)
        )
        self.form.Ribbon_Scroll_Left.setIconSize(
            QSize(
                self.form.Ribbon_Scroll_Left.width() - 6,
                self.form.Ribbon_Scroll_Left.height() - 6,
            )
        )

        self.form.Ribbon_Scroll_Right.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollRightButton_Category", True)
        )
        self.form.Ribbon_Scroll_Right.setIconSize(
            QSize(
                self.form.Ribbon_Scroll_Right.width() - 6,
                self.form.Ribbon_Scroll_Right.height() - 6,
            )
        )

        self.form.MoreCommands.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("OptionButton", True)
        )
        self.form.MoreCommands.setIconSize(
            QSize(
                self.form.MoreCommands.width() - 6, self.form.MoreCommands.height() - 6
            )
        )

        self.form.pinButton_open.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("PinButton_open", True)
        )
        self.form.pinButton_open.setIconSize(
            QSize(
                self.form.pinButton_open.width() - 6,
                self.form.pinButton_open.height() - 6,
            )
        )

        self.form.pinButton_closed.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("PinButton_closed", True)
        )
        self.form.pinButton_closed.setIconSize(
            QSize(
                self.form.pinButton_closed.width() - 6,
                self.form.pinButton_closed.height() - 6,
            )
        )

        if Parameters.ENABLE_BORDER_COLOR is True:
            self.form.EnableBorderColor.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBorderColor.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_BACKGROUND_COLOR is True:
            self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_BACKGROUND_COLOR_HOVER is True:
            self.form.EnableBackGroundColor_Hover.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor_Hover.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_BACKGROUND_COLOR_APP is True:
            self.form.EnableBackGroundColor_App.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor_App.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_BACKGROUND_COLOR_TAB is True:
            self.form.EnableBackGroundColor_Tab.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor_Tab.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_BACKGROUND_COLOR_TITLEBAR is True:
            self.form.EnableBackGroundColor_TitleBar.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor_TitleBar.setCheckState(Qt.CheckState.Unchecked)
        if Parameters.ENABLE_TEXT_COLOR is True:
            self.form.EnableTextColor.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableTextColor.setCheckState(Qt.CheckState.Unchecked)

        # if Parameters.BORDER_TRANSPARANT is True:
        #     self.form.BorderTransparant.setCheckState(Qt.CheckState.Checked)
        # else:
        #     self.form.BorderTransparant.setCheckState(Qt.CheckState.Unchecked)

        self.form.Color_Borders.setProperty(
            "color", QColor(Parameters.COLOR_BORDERS)
        )
        self.form.Color_Background.setProperty("color", QColor(Parameters.COLOR_BACKGROUND))
        self.form.Color_Background_Hover.setProperty(
            "color", QColor(Parameters.COLOR_BACKGROUND_HOVER)
        )
        self.form.Color_Background_App.setProperty(
            "color", QColor(Parameters.COLOR_APPLICATION_BUTTON_BACKGROUND)
        )
        self.form.Color_Background_Tabs.setProperty(
            "color", QColor(Parameters.COLOR_BACKGROUND_TABS)
        )
        self.form.Color_Background_TitleBar.setProperty(
            "color", QColor(Parameters.COLOR_BACKGROUND_TITLEBAR)
        )
        self.form.Color_Font.setProperty(
            "color", QColor(Parameters.COLOR_FONT)
        )


        # Get the icon from the FreeCAD help
        helpMenu = mw.findChildren(QMenu, "&Help")[0]
        helpAction = helpMenu.actions()[0]
        helpIcon = helpAction.icon()

        if helpIcon is not None:
            self.form.HelpButton.setIcon(helpIcon)
        self.form.HelpButton.setMinimumHeight(
            self.form.GenerateJsonExit.minimumHeight()
        )
        
        # Hide the correct ok and cancel button when the form is docked or not
        if Parameters.DOCKED_DIALOGS is True:
            self.form.GenerateJsonExit.setHidden(True)
            self.form.Cancel.setHidden(True)
        else:
            self.form.DockedButtonFrame.setHidden(True)
        # endregion

        # region - connect controls with functions----------------------------------------------------
        #
        # Connect Load dialogs as dockwidgets
        self.form.LoadDialogs.clicked.connect(self.on_LoadDialogs_clicked)
        # Connect Backup
        self.form.EnableBackup.clicked.connect(self.on_EnableBackup_clicked)
        self.form.BackUpLocation.clicked.connect(self.on_BackUpLocation_clicked)
        # Connect the tabbar style
        self.form.TabbarStyle.currentIndexChanged.connect(
            self.on_TabbarStyle_currentIndexChanged
        )
        self.form.ToolbarPositions.currentIndexChanged.connect(
            self.on_ToolbarPositions_currentIndexChanged
        )
        self.form.HideTitleBarFC.clicked.connect(self.on_HideTitleBarFC_clicked)
        self.form.HidePanelTitles.clicked.connect(self.on_HidePanelTitles_clicked)
        # Connect icon sizes
        self.form.LinkIconSizes.clicked.connect(self.on_LinkIconSizes_clicked)
        self.form.IconSize_Small.textChanged.connect(self.on_IconSize_Small_TextChanged)
        self.form.IconSize_Medium.textChanged.connect(self.on_IconSize_Medium_TextChanged)
        self.form.IconSize_Large.textChanged.connect(self.on_IconSize_Large_TextChanged)

        self.form.IconSize_ApplicationButton.textChanged.connect(
            self.on_IconSize_ApplicationButton_TextChanged
        )
        self.form.IconSize_QuickAccessButton.textChanged.connect(
            self.on_IconSize_QuickAccessButton_TextChanged
        )
        self.form.IconSize_rightToolbarButton.textChanged.connect(
            self.on_IconSize_rightToolbarButton_TextChanged
        )
        self.form.TabbarHeight.textChanged.connect(self.on_TabbarHeight_TextChanged)
        # Connect stylesheet
        self.form.StyleSheetLocation.clicked.connect(self.on_StyleSheetLocation_clicked)
        # Connect icon texts
        self.form.ShowText_Small.clicked.connect(self.on_ShowTextSmall_clicked)
        self.form.ShowText_Medium.clicked.connect(self.on_ShowTextMedium_clicked)
        self.form.ShowText_Large.clicked.connect(self.on_ShowTextLarge_clicked)
        self.form.EnableWrap_Medium.clicked.connect(self.on_EnableWrap_Medium_clicked)
        self.form.EnableWrap_Large.clicked.connect(self.on_EnableWrap_Large_clicked)
        # Connect text sizes
        self.form.TextSize_Menus.textChanged.connect(self.on_TextSize_Menus_TextChanged)
        self.form.TextSize_Buttons.textChanged.connect(
            self.on_TextSize_Buttons_TextChanged
        )
        self.form.TextSize_Tabs.textChanged.connect(self.on_TextSize_Tabs_TextChanged)
        self.form.TextSize_Panels.textChanged.connect(
            self.on_TextSize_Panels_TextChanged
        )
        
        # Connect the advanced size settings
        self.form.RibbonHeightOffset.textChanged.connect(
            self.on_RibbonHeightOffset_TextChanged
        )
        self.form.PanelHeightOffset.textChanged.connect(
            self.on_PanelHeightOffset_TextChanged
        )
        self.form.ButtonSizeFactor.textChanged.connect(
            self.on_ButtonSizeFactor_TextChanged
        )
        self.form.MinimumRibbonHeight.textChanged.connect(
            self.on_MinimumRibbonHeight_TextChanged
        )
        self.form.ButtonSpacing.textChanged.connect(
            self.on_ButtonSpacing_TextChanged
        )
        self.form.ResetAdvancedSettings.clicked.connect(self.on_ResetAdvancedSettings_clicked)

        # Connect column width
        self.form.MaxPanelColumn.textChanged.connect(self.on_MaxPanelColumn_TextChanged)
        # Connect debug mode
        self.form.DebugMode.clicked.connect(self.on_DebugMode_clicked)

        # Connect the cancel button
        def Cancel():
            self.on_Cancel_clicked(self)

        self.form.Cancel.connect(self.form.Cancel, SIGNAL("clicked()"), Cancel)
        self.form.Cancel_2.connect(self.form.Cancel_2, SIGNAL("clicked()"), Cancel)

        # Connect the help buttons
        def Help():
            self.on_Helpbutton_clicked(self)

        self.form.HelpButton.connect(self.form.HelpButton, SIGNAL("clicked()"), Help)

        # Connect the button GenerateJsonExit with the function on_GenerateJsonExit_clicked
        def GenerateJsonExit():
            self.on_Close_clicked(self)

        self.form.GenerateJsonExit.connect(self.form.GenerateJsonExit, SIGNAL("clicked()"), GenerateJsonExit)
        self.form.GenerateJsonExit_2.connect(self.form.GenerateJsonExit_2, SIGNAL("clicked()"), GenerateJsonExit)

        # Connect the reset button
        def Reset():
            self.on_Reset_clicked(self)

        self.form.Reset.connect(self.form.Reset, SIGNAL("clicked()"), Reset)

        # Connect the behavior settings
        self.form.EnableEnterEvent.clicked.connect(self.on_EnableEnterEvent_clicked)
        self.form.ScrollSpeed_TabBar.valueChanged.connect(
            self.on_ScrollSpeed_TabBar_valueCHanged
        )
        self.form.ScrollSpeed_Ribbon.valueChanged.connect(
            self.on_ScrollSpeed_Ribbon_valueCHanged
        )
        self.form.ScrollClicks_TabBar.textChanged.connect(
            self.on_ScrollClicks_TabBar_valueCHanged
        )
        self.form.ScrollClicks_Ribbon.textChanged.connect(
            self.on_ScrollClicks_Ribbon_valueCHanged
        )

        # Connect the preferred panel settings
        self.form.PreferedViewPanel.currentIndexChanged.connect(
            self.on_PreferedViewPanel_currentIndexChanged
        )
        # Connect the EnableTools checkbox:
        self.form.EnableToolsPanel.clicked.connect(self.on_EnableToolsPanel_clicked)
        # Connect the overlay setting:
        self.form.OverlayState.currentIndexChanged.connect(self.on_OverlayState_currentIndexChanged)

        # endregion

        # region - Connect the controls for custom icons and colors
        self.form.HideMenuIcon.clicked.connect(self.on_HideMenuIcon_clicked)
        self.form.EnableBackGroundColor.clicked.connect(self.on_EnableBackGroundColor_clicked)
        self.form.Enable_Tab_Scroll_Icon.clicked.connect(self.on_Enable_Tab_Scroll_Icon_clicked)
        self.form.Enable_Ribbon_Scroll_Icon.clicked.connect(self.on_Enable_Ribbon_Scroll_Icon_clicked)
        self.form.Enable_MoreCommands_Icon.clicked.connect(self.on_Enable_MoreCommands_Icon_clicked)
        self.form.Enable_pinButton_Icon.clicked.connect(self.on_Enable_pinButton_Icon_clicked)

        #
        def TabScrollLeft():
            self.on_Tab_Scroll_Left_clicked()

        self.form.Tab_Scroll_Left.connect(
            self.form.Tab_Scroll_Left, SIGNAL("clicked()"), TabScrollLeft
        )

        #
        def TabScrollRight():
            self.on_Tab_Scroll_Right_clicked()

        self.form.Tab_Scroll_Right.connect(
            self.form.Tab_Scroll_Right, SIGNAL("clicked()"), TabScrollRight
        )

        #
        def CategoryScrollLeft():
            self.on_Ribbon_Scroll_Left_clicked()

        self.form.Ribbon_Scroll_Left.connect(
            self.form.Ribbon_Scroll_Left, SIGNAL("clicked()"), CategoryScrollLeft
        )

        #
        def CategoryScrollRight():
            self.on_Ribbon_Scroll_Right_clicked()

        self.form.Ribbon_Scroll_Right.connect(
            self.form.Ribbon_Scroll_Right, SIGNAL("clicked()"), CategoryScrollRight
        )

        #
        def MoreCommands():
            self.on_MoreCommands_clicked()

        self.form.MoreCommands.connect(
            self.form.MoreCommands, SIGNAL("clicked()"), MoreCommands
        )

        #
        def PinButtonOpen():
            self.on_pinButton_open_clicked()

        self.form.pinButton_open.connect(
            self.form.pinButton_open, SIGNAL("clicked()"), PinButtonOpen
        )

        #
        def PinButtonClosed():
            self.on_pinButton_closed_clicked()

        self.form.pinButton_closed.connect(
            self.form.pinButton_closed, SIGNAL("clicked()"), PinButtonClosed
        )
        self.form.EnableBorderColor.clicked.connect(self.on_EnableBorderColor_clicked)
        self.form.EnableBackGroundColor.clicked.connect(self.on_EnableBackGroundColor_clicked)
        self.form.EnableBackGroundColor_Hover.clicked.connect(self.on_EnableBackGroundColor_Hover_clicked)
        self.form.EnableBackGroundColor_App.clicked.connect(self.on_EnableBackGroundColor_App_clicked)
        self.form.EnableBackGroundColor_Tab.clicked.connect(self.on_EnableBackGroundColor_Tab_clicked)
        self.form.EnableBackGroundColor_TitleBar.clicked.connect(self.on_EnableBackGroundColor_TitleBar_clicked)
        self.form.EnableTextColor.clicked.connect(self.on_EnableTextColor_clicked)
                
        # self.form.BorderTransparant.clicked.connect(self.on_BorderTransparant_clicked)
        self.form.Color_Borders.clicked.connect(self.on_Color_Borders_clicked)
        self.form.Color_Background.clicked.connect(self.on_Color_Background_clicked)
        self.form.Color_Background_Hover.clicked.connect(
            self.on_Color_Background_Hover_clicked
        )
        self.form.Color_Background_App.clicked.connect(
            self.on_Color_Background_App_clicked
        )
        self.form.Color_Background_Tabs.clicked.connect(
            self.on_Color_Background_Tabs_clicked
        )
        self.form.Color_Background_TitleBar.clicked.connect(
            self.on_Color_Background_TitleBar_clicked
        )
        self.form.Color_Font.clicked.connect(
            self.on_Color_Font_clicked
        )
        # endregion

        # Set the first tab active
        self.form.tabWidget.setCurrentIndex(0)
        
        # Set a line (QFrame) right from the icon sizes for buttons
        self.form.SizeButtonBox.setFixedWidth(8)
        self.form.SizeButtonBox.setStyleSheet("""border-right: 0.5px solid red;
                                              border-top: 0.5px solid red;
                                              border-bottom: 0.5px solid red;
                                              border-top-right-radius: 5px;
                                              border-bottom-right-radius: 5px;""")
        
        # Restore the cursor
        while QApplication.overrideCursor() is not None:
            QApplication.restoreOverrideCursor()     
        return

    # region - Control functions----------------------------------------------------------------------

    def on_LoadDialogs_clicked(self):
        if self.form.LoadDialogs.isChecked() is True:
            self.ValuesToUpdate["Docked_Dialogs"] = True
            Parameters.DOCKED_DIALOGS = True
        if self.form.LoadDialogs.isChecked() is False:
            self.ValuesToUpdate["Docked_Dialogs"] = False
            Parameters.DOCKED_DIALOGS = False

        # self.settingChanged = True
        return
    
    def on_EnableBackup_clicked(self):
        if self.form.EnableBackup.isChecked() is True:
            self.ValuesToUpdate["BackupEnabled"] = True
            self.Backup = True
        if self.form.EnableBackup.isChecked() is False:
            self.ValuesToUpdate["BackupEnabled"] = False
            self.Backup = False

        self.settingChanged = True
        return

    def on_BackUpLocation_clicked(self):
        BackupFolder = ""
        BackupFolder = StandardFunctions.GetFolder(
            parent=self.form, DefaultPath=Parameters.BACKUP_LOCATION
        )
        if BackupFolder != "":
            self.pathBackup = BackupFolder
            self.form.label_4.setText(BackupFolder)
            self.ValuesToUpdate["BackupFolder"] = BackupFolder
            self.settingChanged = True
        return

    def on_TabbarStyle_currentIndexChanged(self):
        self.ValuesToUpdate["TabBar_Style"] = self.form.TabbarStyle.currentIndex()
        self.settingChanged = True
        return

    def on_ToolbarPositions_currentIndexChanged(self):
        self.ValuesToUpdate["Toolbar_Position"] = (
            self.form.ToolbarPositions.currentIndex()
        )
        self.settingChanged = True
        return

    def on_HideTitleBarFC_clicked(self):
        if self.form.HideTitleBarFC.isChecked() is True:
            self.ValuesToUpdate["Hide_Titlebar_FC"] = True
        if self.form.HideTitleBarFC.isChecked() is False:
            self.ValuesToUpdate["Hide_Titlebar_FC"] = False
        self.settingChanged = True
        
    def on_HidePanelTitles_clicked(self):
        if self.form.HidePanelTitles.isChecked() is True:
            self.ValuesToUpdate["HidePanelTitles"] = True
        if self.form.HidePanelTitles.isChecked() is False:
            self.ValuesToUpdate["HidePanelTitles"] = False
        self.settingChanged = True
        
    def on_LinkIconSizes_clicked(self):
        if self.form.LinkIconSizes.isChecked() is True:
            self.ValuesToUpdate["Link_IconSizes"] = True
            # Set the values for medium and large buttons
            self.form.IconSize_Medium.setValue(Parameters.ICON_SIZE_SMALL * 1.5)
            self.form.IconSize_Large.setValue(Parameters.ICON_SIZE_SMALL * 3)
            # Set the value for the quickaccessbutttons
            self.form.IconSize_QuickAccessButton.setValue(Parameters.ICON_SIZE_SMALL)
            # Link the panel height offset
            self.form.PanelHeightOffset.setValue(Parameters.ICON_SIZE_SMALL)
            # Disable the controls
            self.form.IconSize_Medium.setDisabled(True)
            self.form.IconSize_Large.setDisabled(True)
            self.form.IconSize_QuickAccessButton.setDisabled(True)
            self.form.PanelHeightOffset.setDisabled(True)
            # Show a label that the panel height offset is linked
            self.form.label_44.setVisible(True)
        if self.form.LinkIconSizes.isChecked() is False:
            self.ValuesToUpdate["Link_IconSizes"] = False
            # Disable the controls
            self.form.IconSize_Medium.setEnabled(True)
            self.form.IconSize_Large.setEnabled(True)
            self.form.IconSize_QuickAccessButton.setEnabled(True)
            self.form.PanelHeightOffset.setEnabled(True)
            # Hide a label that the panel height offset is linked
            self.form.label_44.setHidden(True)
        self.settingChanged = True

    def on_IconSize_Small_TextChanged(self):        
        if self.form.LinkIconSizes.isChecked() is True:
            # Set the values for medium and large buttons
            self.form.IconSize_Medium.setValue(int(self.form.IconSize_Small.text()) * 1.5)
            self.form.IconSize_Large.setValue(int(self.form.IconSize_Small.text()) * 3)
            self.form.IconSize_QuickAccessButton.setValue(int(self.form.IconSize_Small.text()))
            self.form.PanelHeightOffset.setValue(int(self.form.IconSize_Small.text()))
        else:
            if (
                int(self.form.IconSize_Small.text()) * 3
                >= int(self.form.IconSize_Medium.text()) * 2
            ):
                max = int(self.form.IconSize_Small.text()) * 3 + int(self.form.ButtonSpacing.text())*2
                self.form.IconSize_Large.setRange(24, max)
            if (
                int(self.form.IconSize_Medium.text()) * 2
                > int(self.form.IconSize_Small.text()) * 3
            ):
                max = int(self.form.IconSize_Medium.text()) * 2 + int(self.form.ButtonSpacing.text())
                self.form.IconSize_Large.setRange(24, max)
                
        self.ValuesToUpdate["IconSize_Small"] = int(self.form.IconSize_Small.text())
        self.settingChanged = True
        return

    def on_IconSize_Medium_TextChanged(self):      
        if (
            int(self.form.IconSize_Small.text()) * 3
            >= int(self.form.IconSize_Medium.text()) * 2
        ):
            max = int(self.form.IconSize_Small.text()) * 3 + int(self.form.ButtonSpacing.text())*2
            self.form.IconSize_Large.setRange(24, max)
        if (
            int(self.form.IconSize_Medium.text()) * 2
            > int(self.form.IconSize_Small.text()) * 3
        ):
            max = int(self.form.IconSize_Medium.text()) * 2 + int(self.form.ButtonSpacing.text())
            self.form.IconSize_Large.setRange(24, max)  
            
        self.ValuesToUpdate["IconSize_Medium"] = int(self.form.IconSize_Medium.text())
        self.settingChanged = True
        return

    def on_IconSize_Large_TextChanged(self):        
        self.ValuesToUpdate["IconSize_Large"] = int(self.form.IconSize_Large.text())
        self.settingChanged = True
        return

    def on_IconSize_ApplicationButton_TextChanged(self):
        self.ValuesToUpdate["ApplicationButtonSize"] = int(
            self.form.IconSize_ApplicationButton.text()
        )
        self.settingChanged = True
        return

    def on_IconSize_QuickAccessButton_TextChanged(self):
        self.ValuesToUpdate["QuickAccessButtonSize"] = int(
            self.form.IconSize_QuickAccessButton.text()
        )
        self.settingChanged = True
        return

    def on_IconSize_rightToolbarButton_TextChanged(self):
        self.ValuesToUpdate["RightToolbarButtonSize"] = int(
            self.form.IconSize_rightToolbarButton.text()
        )
        self.settingChanged = True
        return

    def on_TabbarHeight_TextChanged(self):
        self.ValuesToUpdate["TabBarSize"] = int(self.form.TabbarHeight.text())
        self.settingChanged = True
        return

    def on_TextSize_Menus_TextChanged(self):
        self.ValuesToUpdate["FontSize_Menus"] = int(self.form.TextSize_Menus.text())
        self.settingChanged = True
        return

    def on_TextSize_Buttons_TextChanged(self):
        self.ValuesToUpdate["FontSize_Buttons"] = int(self.form.TextSize_Buttons.text())
        self.settingChanged = True
        return

    def on_TextSize_Tabs_TextChanged(self):
        self.ValuesToUpdate["FontSize_Tabs"] = int(self.form.TextSize_Tabs.text())
        self.settingChanged = True
        return

    def on_TextSize_Panels_TextChanged(self):
        self.ValuesToUpdate["FontSize_Panels"] = int(self.form.TextSize_Panels.text())
        self.settingChanged = True
        return
    
    def on_RibbonHeightOffset_TextChanged(self):
        self.ValuesToUpdate["RibbonHeightOffset"] = int(self.form.RibbonHeightOffset.text())
        self.settingChanged = True
        return
    
    def on_PanelHeightOffset_TextChanged(self):
        self.ValuesToUpdate["PanelHeightOffset"] = int(self.form.PanelHeightOffset.text())
        self.settingChanged = True
        return
    
    def on_ButtonSizeFactor_TextChanged(self):
        self.ValuesToUpdate["SizeFactor"] = float(self.form.ButtonSizeFactor.text())
        self.settingChanged = True
        return
    
    def on_MinimumRibbonHeight_TextChanged(self):
        self.ValuesToUpdate["RibbonMinimumHeight"] = int(self.form.MinimumRibbonHeight.text())
        self.settingChanged = True
        return
    
    def on_ButtonSpacing_TextChanged(self):
        self.ValuesToUpdate["ButtonSpacing"] = int(self.form.ButtonSpacing.text())-3
        self.settingChanged = True
        return
    
    def on_ResetAdvancedSettings_clicked(self):
        self.form.RibbonHeightOffset.setValue(DefaultSettings["RibbonHeightOffset"])
        self.form.PanelHeightOffset.setValue(DefaultSettings["PanelHeightOffset"])
        try:
            self.form.ButtonSizeFactor.setValue(DefaultSettings["SizeFactor"].replace(".", ","))
        except Exception:
            try:
                self.form.ButtonSizeFactor.setValue(DefaultSettings["SizeFactor"].replace(",", "."))
            except Exception:
                pass
        self.form.MinimumRibbonHeight.setValue(DefaultSettings["RibbonMinimumHeight"])
        self.form.ButtonSpacing.setValue(DefaultSettings["ButtonSpacing"])
        self.settingChanged = True
        return

    def on_MaxPanelColumn_TextChanged(self):
        self.ValuesToUpdate["MaxColumnsPerPanel"] = int(self.form.MaxPanelColumn.text())
        self.settingChanged = True
        return

    def on_StyleSheetLocation_clicked(self):
        StyleSheet = ""
        StyleSheet = StandardFunctions.GetFileDialog(
            Filter="Stylesheet (*.qss)",
            parent=self.form,
            DefaultPath=os.path.dirname(Parameters.STYLESHEET),
            SaveAs=False,
        )
        if StyleSheet != "":
            self.form.label_7.setText(StyleSheet)
            self.ValuesToUpdate["Stylesheet"] = StyleSheet
            self.settingChanged = True
        return

    def on_ShowTextSmall_clicked(self):
        if self.form.ShowText_Small.isChecked() is True:
            self.ValuesToUpdate["ShowIconText_Small"] = True
        if self.form.ShowText_Small.isChecked() is False:
            self.ValuesToUpdate["ShowIconText_Small"] = False
        self.settingChanged = True
        return

    def on_ShowTextMedium_clicked(self):
        if self.form.ShowText_Medium.isChecked() is True:
            self.ValuesToUpdate["ShowIconText_Medium"] = True
        if self.form.ShowText_Medium.isChecked() is False:
            self.ValuesToUpdate["ShowIconText_Medium"] = False
        self.settingChanged = True
        return

    def on_ShowTextLarge_clicked(self):
        if self.form.ShowText_Large.isChecked() is True:
            self.ValuesToUpdate["ShowIconText_Large"] = True
        if self.form.ShowText_Large.isChecked() is False:
            self.ValuesToUpdate["ShowIconText_Large"] = False
        self.settingChanged = True
        return

    def on_EnableWrap_Medium_clicked(self):
        if self.form.EnableWrap_Medium.isChecked() is True:
            self.ValuesToUpdate["WrapText_Medium"] = True
        if self.form.EnableWrap_Medium.isChecked() is False:
            self.ValuesToUpdate["WrapText_Medium"] = False
        self.settingChanged = True
        return

    def on_EnableWrap_Large_clicked(self):
        if self.form.EnableWrap_Large.isChecked() is True:
            self.ValuesToUpdate["WrapText_Large"] = True
        if self.form.EnableWrap_Large.isChecked() is False:
            self.ValuesToUpdate["WrapText_Large"] = False
        self.settingChanged = True
        return

    def on_DebugMode_clicked(self):
        if self.form.DebugMode.isChecked() is True:
            self.ValuesToUpdate["DebugMode"] = True
        if self.form.DebugMode.isChecked() is False:
            self.ValuesToUpdate["DebugMode"] = False
        self.settingChanged = True
        return

    def on_EnableEnterEvent_clicked(self):
        if self.form.EnableEnterEvent.isChecked() is True:
            self.ValuesToUpdate["ShowOnHover"] = True
        if self.form.EnableEnterEvent.isChecked() is False:
            self.ValuesToUpdate["ShowOnHover"] = False
        self.settingChanged = True

    def on_ScrollSpeed_TabBar_valueCHanged(self):
        self.ValuesToUpdate["TabBar_Scroll"] = self.form.ScrollSpeed_TabBar.value()
        self.settingChanged = True

    def on_ScrollSpeed_Ribbon_valueCHanged(self):
        self.ValuesToUpdate["Ribbon_Scroll"] = self.form.ScrollSpeed_Ribbon.value()
        self.settingChanged = True

    def on_ScrollClicks_TabBar_valueCHanged(self):
        self.ValuesToUpdate["TabBar_Click"] = self.form.ScrollClicks_TabBar.value()
        self.settingChanged = True

    def on_ScrollClicks_Ribbon_valueCHanged(self):
        self.ValuesToUpdate["Ribbon_Click"] = self.form.ScrollClicks_Ribbon.value()
        self.settingChanged = True

    def on_PreferedViewPanel_currentIndexChanged(self):
        self.ValuesToUpdate["Preferred_view"] = (
            self.form.PreferedViewPanel.currentIndex()
        )
        self.settingChanged = True
        return

    def on_EnableToolsPanel_clicked(self):
        if self.form.EnableToolsPanel.isChecked() is True:
            self.ValuesToUpdate["UseToolsPanel"] = True
        if self.form.EnableToolsPanel.isChecked() is False:
            self.ValuesToUpdate["UseToolsPanel"] = False
        self.settingChanged = True
        return

    def on_OverlayState_currentIndexChanged(self):
        self.ValuesToUpdate["OverlayState"] = self.form.OverlayState.currentIndex()

        # Disable the texts because they are not compatible with FreeCAD's overlay
        self.form.ShowText_Small.setDisabled(True)
        self.form.ShowText_Medium.setDisabled(True)
        self.form.ShowText_Large.setDisabled(True)
        self.form.EnableWrap_Medium.setDisabled(True)
        self.form.EnableWrap_Large.setDisabled(True)
        self.settingChanged = True
        return
    
    def on_HideMenuIcon_clicked(self):
        if self.form.HideMenuIcon.isChecked() is True:
            self.ValuesToUpdate["HideMenuIcon"] = True
        if self.form.HideMenuIcon.isChecked() is False:
            self.ValuesToUpdate["HideMenuIcon"] = False
        self.settingChanged = True
        return

    def on_Enable_Tab_Scroll_Icon_clicked(self):
        if self.form.Enable_Tab_Scroll_Icon.isChecked() is True:
            self.ValuesToUpdate["Enable_Tab_Scroll_Icon"] = True
        if self.form.Enable_Tab_Scroll_Icon.isChecked() is False:
            self.ValuesToUpdate["Enable_Tab_Scroll_Icon"] = False
        self.settingChanged = True
        return
    
    def on_Enable_Ribbon_Scroll_Icon_clicked(self):
        if self.form.Enable_Ribbon_Scroll_Icon.isChecked() is True:
            self.ValuesToUpdate["Enable_Ribbon_Scroll_Icon"] = True
        if self.form.Enable_Ribbon_Scroll_Icon.isChecked() is False:
            self.ValuesToUpdate["Enable_Ribbon_Scroll_Icon"] = False
        self.settingChanged = True
        return
    
    def on_Enable_MoreCommands_Icon_clicked(self):
        if self.form.Enable_MoreCommands_Icon.isChecked() is True:
            self.ValuesToUpdate["Enable_MoreCommands_Icon"] = True
        if self.form.Enable_MoreCommands_Icon.isChecked() is False:
            self.ValuesToUpdate["Enable_MoreCommands_Icon"] = False
        self.settingChanged = True
        return
    
    def on_Enable_pinButton_Icon_clicked(self):
        if self.form.Enable_pinButton_Icon.isChecked() is True:
            self.ValuesToUpdate["Enable_pinButton_Icon"] = True
        if self.form.Enable_pinButton_Icon.isChecked() is False:
            self.ValuesToUpdate["Enable_pinButton_Icon"] = False
        self.settingChanged = True
        return

    # region - Color and icon buttons
    def on_Tab_Scroll_Left_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.SCROLL_LEFT_BUTTON_TAB)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=None,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting("ScrollLeftButton_Tab", File)
            self.form.Tab_Scroll_Left.setIcon(QIcon(QPixmap(File)))
            self.form.Tab_Scroll_Left.setIconSize(
                QSize(
                    self.form.Tab_Scroll_Left.width() - 6,
                    self.form.Tab_Scroll_Left.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_Tab_Scroll_Right_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.SCROLL_RIGHT_BUTTON_TAB)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting("ScrollRightButton_Tab", File)
            self.form.Tab_Scroll_Right.setIcon(QIcon(QPixmap(File)))
            self.form.Tab_Scroll_Right.setIconSize(
                QSize(
                    self.form.Tab_Scroll_Right.width() - 6,
                    self.form.Tab_Scroll_Right.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_Ribbon_Scroll_Left_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.SCROLL_LEFT_BUTTON_CATEGORY)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting(
                "ScrollLeftButton_Category", File
            )
            self.form.Ribbon_Scroll_Left.setIcon(QIcon(QPixmap(File)))
            self.form.Ribbon_Scroll_Left.setIconSize(
                QSize(
                    self.form.Ribbon_Scroll_Left.width() - 6,
                    self.form.Ribbon_Scroll_Left.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_Ribbon_Scroll_Right_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.SCROLL_RIGHT_BUTTON_CATEGORY)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting(
                "ScrollRightButton_Category", File
            )
            self.form.Ribbon_Scroll_Right.setIcon(QIcon(QPixmap(File)))
            self.form.Ribbon_Scroll_Right.setIconSize(
                QSize(
                    self.form.Ribbon_Scroll_Right.width() - 6,
                    self.form.Ribbon_Scroll_Right.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_MoreCommands_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.OPTION_BUTTON)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting("OptionButton", File)
            self.form.MoreCommands.setIcon(QIcon(QPixmap(File)))
            self.form.MoreCommands.setIconSize(
                QSize(
                    self.form.MoreCommands.width() - 6,
                    self.form.MoreCommands.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_pinButton_open_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.PIN_BUTTON_OPEN)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting("PinButton_open", File)
            self.form.pinButton_open.setIcon(QIcon(QPixmap(File)))
            self.form.pinButton_open.setIconSize(
                QSize(
                    self.form.pinButton_open.width() - 6,
                    self.form.pinButton_open.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_pinButton_closed_clicked(self):
        # Define th edefault path
        DefaultPath = os.path.dirname(Parameters.PIN_BUTTON_CLOSED)
        if DefaultSettings != "":
            DefaultPath = Parameters.ICON_LOCATION
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=DefaultPath,
            SaveAs=False,
        )
        # if File is not nothing, set the icon in settings and on the button
        if File is not None and File != "" and os.path.isfile(File):
            Parameters_Ribbon.Settings.SetStringSetting("PinButton_closed", File)
            self.form.pinButton_closed.setIcon(QIcon(QPixmap(File)))
            self.form.pinButton_closed.setIconSize(
                QSize(
                    self.form.pinButton_closed.width() - 6,
                    self.form.pinButton_closed.height() - 6,
                )
            )
            self.settingChanged = True
        return

    def on_EnableBorderColor_clicked(self):
        self.ValuesToUpdate["EnableBorderColor"] = self.form.EnableBorderColor.isChecked()
        self.settingChanged = True
        return
    
    def on_EnableBackGroundColor_clicked(self):
        self.ValuesToUpdate["EnableBackGroundColor"] = self.form.EnableBackGroundColor.isChecked()
        self.settingChanged = True
        return
    
    def on_EnableBackGroundColor_Hover_clicked(self):
        self.ValuesToUpdate["EnableBackGroundColor_Hover"] = self.form.EnableBackGroundColor_Hover.isChecked()
        self.settingChanged = True
        return
    
    def on_EnableBackGroundColor_App_clicked(self):
        self.ValuesToUpdate["EnableBackGroundColor_App"] = self.form.EnableBackGroundColor_App.isChecked()
        self.settingChanged = True
        return
    
    def on_EnableBackGroundColor_Tab_clicked(self):
        self.ValuesToUpdate["EnableBackGroundColor_Tab"] = self.form.EnableBackGroundColor_Tab.isChecked()
        self.settingChanged = True
        return
    
    def on_EnableBackGroundColor_TitleBar_clicked(self):
        self.ValuesToUpdate["EnableBackGroundColor_TitleBar"] = self.form.EnableBackGroundColor_TitleBar.isChecked()
        self.settingChanged = True
        return
    
    def on_EnableTextColor_clicked(self):
        self.ValuesToUpdate["EnableTextColor"] = self.form.EnableTextColor.isChecked()
        self.settingChanged = True
        return

    def on_Color_Borders_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Borders.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Borders"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return

    def on_BorderTransparant_clicked(self):
        try:
            if self.form.BorderTransparant.isChecked() is True:
                self.ValuesToUpdate["BorderTransparant"] = True
            if self.form.BorderTransparant.isChecked() is False:
                self.ValuesToUpdate["BorderTransparant"] = False
        except Exception:
            pass
        self.settingChanged = True
        
    def on_Color_Background_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Background.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Background"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return

    def on_Color_Background_Hover_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Background_Hover.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Background_Hover"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return

    def on_Color_Background_App_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Background_App.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Background_App"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return
    
    def on_Color_Background_Tabs_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Background_Tabs.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Background_Tabs"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return
    
    def on_Color_Background_TitleBar_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Background_TitleBar.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Background_TitleBar"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return
    
    def on_Color_Font_clicked(self):
        try:
            Color = QColor(
                self.form.Color_Font.property("color")
            ).toTuple()  # RGBA tupple
            HexColor = StandardFunctions.ColorConvertor(
                Color, Color[3] / 255, True, False
            )
            self.ValuesToUpdate["Color_Font"] = HexColor
            self.settingChanged = True
        except Exception:
            pass
        return

    # endregion

    @staticmethod
    def on_Cancel_clicked(self):
        with QScopedCursorOverride():
            # Save docked dialogs
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Docked_Dialogs", self.OriginalValues["Docked_Dialogs"]
            )
            # Save backup settings
            Parameters_Ribbon.Settings.SetBoolSetting(
                "BackupEnabled", self.OriginalValues["BackupEnabled"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "BackupFolder", self.OriginalValues["BackupFolder"]
            )
            # Save tabBar style
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBar_Style", self.OriginalValues["TabBar_Style"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "Toolbar_Position", self.OriginalValues["Toolbar_Position"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Hide_Titlebar_FC", self.OriginalValues["Hide_Titlebar_FC"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "HidePanelTitles", self.OriginalValues["HidePanelTitles"]
            )
            # Save icon sizes
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Link_IconSizes", self.OriginalValues["Link_IconSizes"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "IconSize_Small", int(self.OriginalValues["IconSize_Small"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "IconSize_Medium", int(self.OriginalValues["IconSize_Medium"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "IconSize_Large", int(self.OriginalValues["IconSize_Large"])
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Stylesheet", self.OriginalValues["Stylesheet"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "ApplicationButtonSize", int(self.OriginalValues["ApplicationButtonSize"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "QuickAccessButtonSize", int(self.OriginalValues["QuickAccessButtonSize"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBarSize", int(self.OriginalValues["TabBarSize"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "RightToolbarButtonSize", int(self.OriginalValues["RightToolbarButtonSize"])
            )
            # Save text settings
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowIconText_Small", self.OriginalValues["ShowIconText_Small"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowIconText_Medium", self.OriginalValues["ShowIconText_Medium"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowIconText_Large", self.OriginalValues["ShowIconText_Large"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "WrapText_Medium", self.OriginalValues["WrapText_Medium"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "WrapText_Large", self.OriginalValues["WrapText_Large"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Menus", self.OriginalValues["FontSize_Menus"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Buttons", self.OriginalValues["FontSize_Buttons"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Tabs", self.OriginalValues["FontSize_Tabs"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Panels", self.OriginalValues["FontSize_Panels"]
            )
            # Save No of columns
            Parameters_Ribbon.Settings.SetIntSetting(
                "MaxColumnsPerPanel", int(self.OriginalValues["MaxColumnsPerPanel"])
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "DebugMode", self.OriginalValues["DebugMode"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowOnHover", self.OriginalValues["ShowOnHover"]
            )
            # Save behavior settings
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBar_Scroll", self.OriginalValues["TabBar_Scroll"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "Ribbon_Scroll", self.OriginalValues["Ribbon_Scroll"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBar_Click", self.OriginalValues["TabBar_Click"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "Ribbon_Click", self.OriginalValues["Ribbon_Click"]
            )
            # Save the preferred toolbars
            Parameters_Ribbon.Settings.SetIntSetting(
                "Preferred_view", self.OriginalValues["Preferred_view"]
            )
            # Set the use of the tools panel
            Parameters_Ribbon.Settings.SetBoolSetting(
                "UseToolsPanel", self.OriginalValues["UseToolsPanel"]
            )
            # Set the use of FreeCAD's overlay function
            Parameters_Ribbon.Settings.SetIntSetting(
                "OverlayState", self.OriginalValues["OverlayState"]
            )
            # Parameters_Ribbon.Settings.SetBoolSetting(
            #     "UseOverlay", self.OriginalValues["UseOverlay"]
            # )
            # Parameters_Ribbon.Settings.SetBoolSetting(
            #     "UseFCOverlay", self.OriginalValues["UseFCOverlay"]
            # )
            # Set the use of custom icons
            Parameters_Ribbon.Settings.SetBoolSetting(
                "HideMenuIcon", self.OriginalValues["HideMenuIcon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_Tab_Scroll_Icon", self.OriginalValues["Enable_Tab_Scroll_Icon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_Ribbon_Scroll_Icon", self.OriginalValues["Enable_Ribbon_Scroll_Icon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_MoreCommands_Icon", self.OriginalValues["Enable_MoreCommands_Icon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_pinButton_Icon", self.OriginalValues["Enable_pinButton_Icon"]
            )        
            # Set the use of custom colors
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBorderColor", self.OriginalValues["EnableBorderColor"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor", self.OriginalValues["EnableBackGroundColor"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_Hover", self.OriginalValues["EnableBackGroundColor_Hover"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_App", self.OriginalValues["EnableBackGroundColor_App"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_Tab", self.OriginalValues["EnableBackGroundColor_Tab"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_TitleBar", self.OriginalValues["EnableBackGroundColor_TitleBar"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableTextColor", self.OriginalValues["EnableTextColor"]
            )
            # Parameters_Ribbon.Settings.SetBoolSetting(
            #     "BorderTransparant", self.OriginalValues["BorderTransparant"]
            # )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Borders", self.OriginalValues["Color_Borders"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_Hover", self.OriginalValues["Color_Background_Hover"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_App", self.OriginalValues["Color_Background_App"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_Tabs", self.OriginalValues["Color_Background_Tabs"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_TitleBar", self.OriginalValues["Color_Background_TitleBar"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Font", self.OriginalValues["Color_Font"]
            )

            # Set the size of the window to the previous state
            Parameters_Ribbon.Settings.SetIntSetting(
                "SettingsDialog_Height", self.form.height()
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "SettingsDialog_Width", self.form.width()
            )
            
            # Set the advanced size settings to the previous state
            Parameters_Ribbon.Settings.SetFloatSetting("SizeFactor", self.OriginalValues["SizeFactor"])
            Parameters_Ribbon.Settings.SetIntSetting("PanelHeightOffset", self.OriginalValues["PanelHeightOffset"])
            Parameters_Ribbon.Settings.SetIntSetting("RibbonHeightOffset", self.OriginalValues["RibbonHeightOffset"])
            Parameters_Ribbon.Settings.SetIntSetting("RibbonMinimumHeight", self.OriginalValues["RibbonMinimumHeight"])
            Parameters_Ribbon.Settings.SetIntSetting("ButtonSpacing", self.OriginalValues["ButtonSpacing"])

            # Close the dockwidget as well, if there is one
            DockWidget = mw.findChild(QDockWidget, "RibbonSettings")
            if DockWidget is not None:
                DockWidget.deleteLater()
            
            # Emit a close signal
            self.closeSignal.emit()
            # Close the form
            self.form.close()
        return

    @staticmethod
    def on_Close_clicked(self):
        with QScopedCursorOverride():
            # Save docked dialogs
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Docked_Dialogs", self.ValuesToUpdate["Docked_Dialogs"]
            )
            # Save backup settings
            Parameters_Ribbon.Settings.SetBoolSetting(
                "BackupEnabled", self.ValuesToUpdate["BackupEnabled"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "BackupFolder", self.ValuesToUpdate["BackupFolder"]
            )
            # Save tabBar style
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBar_Style", self.ValuesToUpdate["TabBar_Style"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "Toolbar_Position", self.ValuesToUpdate["Toolbar_Position"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Hide_Titlebar_FC", self.ValuesToUpdate["Hide_Titlebar_FC"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "HidePanelTitles", self.ValuesToUpdate["HidePanelTitles"]
            )
            # Save icon sizes
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Link_IconSizes", self.ValuesToUpdate["Link_IconSizes"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "IconSize_Small", int(self.ValuesToUpdate["IconSize_Small"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "IconSize_Medium", int(self.ValuesToUpdate["IconSize_Medium"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "IconSize_Large", int(self.ValuesToUpdate["IconSize_Large"])
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Stylesheet", self.ValuesToUpdate["Stylesheet"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "ApplicationButtonSize", int(self.ValuesToUpdate["ApplicationButtonSize"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "QuickAccessButtonSize", int(self.ValuesToUpdate["QuickAccessButtonSize"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBarSize", int(self.ValuesToUpdate["TabBarSize"])
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "RightToolbarButtonSize", int(self.ValuesToUpdate["RightToolbarButtonSize"])
            )
            # Save text settings
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowIconText_Small", self.ValuesToUpdate["ShowIconText_Small"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowIconText_Medium", self.ValuesToUpdate["ShowIconText_Medium"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowIconText_Large", self.ValuesToUpdate["ShowIconText_Large"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "WrapText_Medium", self.ValuesToUpdate["WrapText_Medium"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "WrapText_Large", self.ValuesToUpdate["WrapText_Large"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Menus", self.ValuesToUpdate["FontSize_Menus"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Buttons", self.ValuesToUpdate["FontSize_Buttons"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Tabs", self.ValuesToUpdate["FontSize_Tabs"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "FontSize_Panels", self.ValuesToUpdate["FontSize_Panels"]
            )
            # Save No of columns
            Parameters_Ribbon.Settings.SetIntSetting(
                "MaxColumnsPerPanel", int(self.ValuesToUpdate["MaxColumnsPerPanel"])
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "DebugMode", self.ValuesToUpdate["DebugMode"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "ShowOnHover", self.ValuesToUpdate["ShowOnHover"]
            )
            # Save behavior settings
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBar_Scroll", self.ValuesToUpdate["TabBar_Scroll"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "Ribbon_Scroll", self.ValuesToUpdate["Ribbon_Scroll"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "TabBar_Click", self.ValuesToUpdate["TabBar_Click"]
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "Ribbon_Click", self.ValuesToUpdate["Ribbon_Click"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Shortcut_Application", self.ValuesToUpdate["Shortcut_Application"]
            )
            # Save the preferred toolbars
            Parameters_Ribbon.Settings.SetIntSetting(
                "Preferred_view", self.ValuesToUpdate["Preferred_view"]
            )
            # Set the use of the tools panel
            Parameters_Ribbon.Settings.SetBoolSetting(
                "UseToolsPanel", self.ValuesToUpdate["UseToolsPanel"]
            )
            # Set the use of FreeCAD's overlay function
            Parameters_Ribbon.Settings.SetIntSetting(
                "OverlayState", self.ValuesToUpdate["OverlayState"]
            )
            # Parameters_Ribbon.Settings.SetBoolSetting(
            #     "UseOverlay", self.ValuesToUpdate["UseOverlay"]
            # )
            # Parameters_Ribbon.Settings.SetBoolSetting(
            #     "UseFCOverlay", self.ValuesToUpdate["UseFCOverlay"]
            # )
            # Set the use of custom icons
            Parameters_Ribbon.Settings.SetBoolSetting(
                "HideMenuIcon", self.ValuesToUpdate["HideMenuIcon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_Tab_Scroll_Icon", self.ValuesToUpdate["Enable_Tab_Scroll_Icon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_Ribbon_Scroll_Icon", self.ValuesToUpdate["Enable_Ribbon_Scroll_Icon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_MoreCommands_Icon", self.ValuesToUpdate["Enable_MoreCommands_Icon"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "Enable_pinButton_Icon", self.ValuesToUpdate["Enable_pinButton_Icon"]
            )   
            # Set the use of custom colors
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBorderColor", self.ValuesToUpdate["EnableBorderColor"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor", self.ValuesToUpdate["EnableBackGroundColor"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_Hover", self.ValuesToUpdate["EnableBackGroundColor_Hover"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_App", self.ValuesToUpdate["EnableBackGroundColor_App"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_Tab", self.ValuesToUpdate["EnableBackGroundColor_Tab"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableBackGroundColor_TitleBar", self.ValuesToUpdate["EnableBackGroundColor_TitleBar"]
            )
            Parameters_Ribbon.Settings.SetBoolSetting(
                "EnableTextColor", self.ValuesToUpdate["EnableTextColor"]
            )
            # Parameters_Ribbon.Settings.SetBoolSetting(
            #     "BorderTransparant", self.ValuesToUpdate["BorderTransparant"]
            # )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Borders", self.ValuesToUpdate["Color_Borders"]
            )
            Parameters_Ribbon.Settings.SetStringSetting("Color_Background", self.ValuesToUpdate["Color_Background"])
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_Hover", self.ValuesToUpdate["Color_Background_Hover"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_App", self.ValuesToUpdate["Color_Background_App"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_Tabs", self.ValuesToUpdate["Color_Background_Tabs"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Background_TitleBar", self.ValuesToUpdate["Color_Background_TitleBar"]
            )
            Parameters_Ribbon.Settings.SetStringSetting(
                "Color_Font", self.ValuesToUpdate["Color_Font"]
            )

            # Set the size of the window to the previous state
            Parameters_Ribbon.Settings.SetIntSetting(
                "SettingsDialog_Height", self.form.height()
            )
            Parameters_Ribbon.Settings.SetIntSetting(
                "SettingsDialog_Width", self.form.width()
            )
            
            # Set the advanced size settings to the previous state
            Parameters_Ribbon.Settings.SetFloatSetting("SizeFactor", self.ValuesToUpdate["SizeFactor"])
            Parameters_Ribbon.Settings.SetIntSetting("PanelHeightOffset", self.ValuesToUpdate["PanelHeightOffset"])
            Parameters_Ribbon.Settings.SetIntSetting("RibbonHeightOffset", self.ValuesToUpdate["RibbonHeightOffset"])
            Parameters_Ribbon.Settings.SetIntSetting("RibbonMinimumHeight", self.ValuesToUpdate["RibbonMinimumHeight"])
            Parameters_Ribbon.Settings.SetIntSetting("ButtonSpacing", self.ValuesToUpdate["ButtonSpacing"])

            # Close the dockwidget as well, if there is one
            DockWidget = mw.findChild(QDockWidget, "RibbonSettings")
            if DockWidget is not None:
                DockWidget.deleteLater()
                
                # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
                # mw.centralWidget().setFixedWidth(RibbonBar.CentralWidgetWidth[0])
                

            # Emit a close signal
            self.closeSignal.emit()
            # Close the form
            self.form.close()
            # show the restart dialog
            if self.settingChanged is True:
                result = StandardFunctions.RestartDialog(includeIcons=True)
                if result == "no":
                    App.saveParameter()
        return

    @staticmethod
    def on_Helpbutton_clicked(self):
        if self.ReproAdress != "" or self.ReproAdress is not None:
            if not self.ReproAdress.endswith("/"):
                self.ReproAdress = self.ReproAdress + "/"

            Adress = self.ReproAdress + "wiki"
            webbrowser.open(Adress, new=2, autoraise=True)
        return

    @staticmethod
    def on_Reset_clicked(self):
        # load all settings
        self.form.LoadDialogs.setChecked(DefaultSettings["Docked_Dialogs"])
        self.form.EnableBackup.setChecked(DefaultSettings["BackupEnabled"])
        self.form.label_4.setText(DefaultSettings["BackupFolder"])
        self.form.TabbarStyle.setCurrentIndex(DefaultSettings["TabBar_Style"])
        self.form.ToolbarPositions.setCurrentIndex(DefaultSettings["Toolbar_Position"])
        if DefaultSettings["Hide_Titlebar_FC"] is True:
            self.form.HideTitleBarFC.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.HideTitleBarFC.setCheckState(Qt.CheckState.Unchecked)
        if DefaultSettings["HidePanelTitles"] is True:
            self.form.HidePanelTitles.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.HidePanelTitles.setCheckState(Qt.CheckState.Unchecked)
        
        if DefaultSettings["Link_IconSizes"] is True:
            self.form.LinkIconSizes.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.LinkIconSizes.setCheckState(Qt.CheckState.Unchecked)
        self.form.IconSize_Small.setValue(DefaultSettings["IconSize_Small"])
        self.form.IconSize_Medium.setValue(DefaultSettings["IconSize_Medium"])
        self.form.IconSize_Large.setValue(DefaultSettings["IconSize_Large"])
        self.form.IconSize_ApplicationButton.setValue(
            DefaultSettings["ApplicationButtonSize"]
        )
        self.form.IconSize_QuickAccessButton.setValue(
            DefaultSettings["QuickAccessButtonSize"]
        )
        self.form.IconSize_rightToolbarButton.setValue(
            DefaultSettings["RightToolbarButtonSize"]
        )
        self.form.TabbarHeight.setValue(DefaultSettings["TabBarSize"])
        self.form.label_7.setText(DefaultSettings["Stylesheet"])
        if DefaultSettings["ShowIconText_Small"] is True:
            self.form.ShowText_Small.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.ShowText_Small.setCheckState(Qt.CheckState.Unchecked)
        if DefaultSettings["ShowIconText_Medium"] is True:
            self.form.ShowText_Medium.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.ShowText_Medium.setCheckState(Qt.CheckState.Unchecked)
        if DefaultSettings["ShowIconText_Large"] is True:
            self.form.ShowText_Large.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.ShowText_Large.setCheckState(Qt.CheckState.Unchecked)

        self.form.TextSize_Menus.setValue(DefaultSettings["FontSize_Menus"])
        self.form.TextSize_Buttons.setValue(DefaultSettings["FontSize_Buttons"])
        self.form.TextSize_Tabs.setValue(DefaultSettings["FontSize_Tabs"])
        self.form.TextSize_Panels.setValue(DefaultSettings["FontSize_Panels"])

        self.form.MaxPanelColumn.setValue(DefaultSettings["MaxColumnsPerPanel"])

        if DefaultSettings["DebugMode"] is True:
            self.form.DebugMode.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.DebugMode.setCheckState(Qt.CheckState.Unchecked)

        if DefaultSettings["ShowOnHover"] is True:
            self.form.EnableEnterEvent.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableEnterEvent.setCheckState(Qt.CheckState.Unchecked)

        self.form.ScrollSpeed_TabBar.setValue(DefaultSettings["TabBar_Scroll"])
        self.form.ScrollSpeed_Ribbon.setValue(DefaultSettings["Ribbon_Scroll"])
        self.form.ScrollClicks_TabBar.setValue(DefaultSettings["TabBar_Click"])
        self.form.ScrollClicks_Ribbon.setValue(DefaultSettings["Ribbon_Click"])

        self.form.PreferedViewPanel.setCurrentIndex(DefaultSettings["Preferred_view"])
        if DefaultSettings["UseToolsPanel"] is True:
            self.form.EnableToolsPanel.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableToolsPanel.setCheckState(Qt.CheckState.Unchecked)
        self.form.OverlayState.setCurrentIndex(DefaultSettings["OverlayState"])
        # if DefaultSettings["UseOverlay"] is True:
        #     self.form.EnableOverlay.setChecked(True)
        # else:
        #     self.form.EnableOverlay.setChecked(False)
        # if DefaultSettings["UseFCOverlay"] is True:
        #     self.form.FCOverlayEnabled.setCheckState(Qt.CheckState.Checked)
        # else:
        #     self.form.FCOverlayEnabled.setCheckState(Qt.CheckState.Unchecked)
        if DefaultSettings["EnableBackGroundColor"] is True:
            self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Checked)
        else:
            self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Unchecked)

        self.settingChanged = True

        # Set the color and icon buttons
        self.form.HideMenuIcon.setCheckState(Qt.CheckState.Unchecked)
        self.form.Enable_Tab_Scroll_Icon.setCheckState(Qt.CheckState.Unchecked)
        self.form.Enable_Ribbon_Scroll_Icon.setCheckState(Qt.CheckState.Unchecked)
        self.form.Enable_MoreCommands_Icon.setCheckState(Qt.CheckState.Unchecked)
        self.form.Enable_pinButton_Icon.setCheckState(Qt.CheckState.Unchecked)

        self.form.Tab_Scroll_Left.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollLeftButton_Tab", False)
        )
        self.form.Tab_Scroll_Left.setIconSize(
            QSize(
                self.form.Tab_Scroll_Left.width() - 6,
                self.form.Tab_Scroll_Left.height() - 6,
            )
        )

        self.form.Tab_Scroll_Right.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollRightButton_Tab", False)
        )
        self.form.Tab_Scroll_Right.setIconSize(
            QSize(
                self.form.Tab_Scroll_Right.width() - 6,
                self.form.Tab_Scroll_Right.height() - 6,
            )
        )

        self.form.Ribbon_Scroll_Left.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollLeftButton_Category", False)
        )
        self.form.Ribbon_Scroll_Left.setIconSize(
            QSize(
                self.form.Ribbon_Scroll_Left.width() - 6,
                self.form.Ribbon_Scroll_Left.height() - 6,
            )
        )

        self.form.Ribbon_Scroll_Right.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("ScrollRightButton_Category", False)
        )
        self.form.Ribbon_Scroll_Right.setIconSize(
            QSize(
                self.form.Ribbon_Scroll_Right.width() - 6,
                self.form.Ribbon_Scroll_Right.height() - 6,
            )
        )

        self.form.MoreCommands.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("OptionButton", False)
        )
        self.form.MoreCommands.setIconSize(
            QSize(
                self.form.MoreCommands.width() - 6, self.form.MoreCommands.height() - 6
            )
        )

        self.form.pinButton_open.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("PinButton_open", False)
        )
        self.form.pinButton_open.setIconSize(
            QSize(
                self.form.pinButton_open.width() - 6,
                self.form.pinButton_open.height() - 6,
            )
        )

        self.form.pinButton_closed.setIcon(
            StyleMapping_Ribbon.ReturnStyleItem("PinButton_closed", False)
        )
        self.form.pinButton_closed.setIconSize(
            QSize(
                self.form.pinButton_closed.width() - 6,
                self.form.pinButton_closed.height() - 6,
            )
        )
        
        self.form.EnableBorderColor.setCheckState(Qt.CheckState.Unchecked)
        self.form.EnableBackGroundColor.setCheckState(Qt.CheckState.Unchecked)
        self.form.EnableBackGroundColor_Hover.setCheckState(Qt.CheckState.Unchecked)
        self.form.EnableBackGroundColor_App.setCheckState(Qt.CheckState.Unchecked)
        self.form.EnableBackGroundColor_Tab.setCheckState(Qt.CheckState.Unchecked)
        self.form.EnableBackGroundColor_TitleBar.setCheckState(Qt.CheckState.Unchecked)
        self.form.EnableTextColor.setCheckState(Qt.CheckState.Unchecked)

        self.form.Color_Borders.setProperty(
            "color", QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Borders"))
        )
        self.form.Color_Background.setProperty("color", QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Background")))
        self.form.Color_Background_Hover.setProperty(
            "color",
            QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Background_Hover")),
        )
        self.form.Color_Background_App.setProperty(
            "color", QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Background_App"))
        )
        self.form.Color_Background_Tabs.setProperty(
            "color", QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Background_Tabs"))
        )
        self.form.Color_Background_TitleBar.setProperty(
            "color", QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Background_TitleBar"))
        )
        self.form.Color_Font.setProperty(
            "color", QColor(StyleMapping_Ribbon.ReturnStyleItem("Color_Font"))
        )
        
        self.form.RibbonHeightOffset.setValue(DefaultSettings["RibbonHeightOffset"])
        self.form.PanelHeightOffset.setValue(DefaultSettings["PanelHeightOffset"])
        self.form.ButtonSizeFactor.setValue(DefaultSettings["SizeFactor"])
        self.form.MinimumRibbonHeight.setValue(DefaultSettings["RibbonMinimumHeight"])
        self.form.ButtonSpacing.setValue(DefaultSettings["ButtonSpacing"])
        return

    # endregion---------------------------------------------------------------------------------------


class EventInspector_Ribbon_3(QObject):
    form = None

    def __init__(self, parent):
        self.form = parent
        super(EventInspector_Ribbon_3, self).__init__(parent)

    def eventFilter(self, obj, event):
        import FCBinding

        # Show the mainwindow after the application is activated
        if event.type() == QEvent.Type.Close:
            # self.closeSignal.emit()
            mw: QMainWindow = Gui.getMainWindow()
            RibbonBar: FCBinding.ModernMenu = mw.findChild(
                FCBinding.ModernMenu, "Ribbon"
            )
            return False

        if event.type() == QEvent.Type.WindowStateChange:
            # self.closeSignal.emit()
            mw = Gui.getMainWindow()
            if self.form.windowState() == Qt.WindowState.WindowMinimized:
                RibbonBar: FCBinding.ModernMenu = mw.findChild(
                    FCBinding.ModernMenu, "Ribbon"
                )
                self.EnableRibbonToolbarsAndMenus(RibbonBar=RibbonBar)
            else:
                RibbonBar: FCBinding.ModernMenu = mw.findChild(
                    FCBinding.ModernMenu, "Ribbon"
                )
                self.DisableRibbonToolbarsAndMenus(RibbonBar=RibbonBar)
            return False

        return False

    def EnableRibbonToolbarsAndMenus(self, RibbonBar):
        RibbonBar.rightToolBar().setEnabled(True)
        RibbonBar.quickAccessToolBar().setEnabled(True)
        RibbonBar.applicationOptionButton().setEnabled(True)
        RibbonBar.DesignMenuLoaded = False
        Gui.updateGui()
        return

    def DisableRibbonToolbarsAndMenus(self, RibbonBar):
        RibbonBar.rightToolBar().setDisabled(True)
        RibbonBar.quickAccessToolBar().setDisabled(True)
        RibbonBar.applicationOptionButton().setDisabled(True)
        RibbonBar.DesignMenuLoaded = True
        Gui.updateGui()
        return


def main():
    # Get the form
    Dialog = LoadDialog().form
    # Show the form
    Dialog.show()

    return
