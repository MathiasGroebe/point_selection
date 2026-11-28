__author__ = 'Mathias Gröbe'
__date__ = '2025-11-25'
__copyright__ = '(C) 2025 by Mathias Gröbe'

import os
import configparser

from qgis.core import QgsProcessingLayerPostProcessorInterface


class LayerStylePostProcessor(QgsProcessingLayerPostProcessorInterface):

    def __init__(self, style_path):
        super().__init__()
        self.style_path = style_path

    def postProcessLayer(self, layer, context, feedback):
        if not os.path.isfile(self.style_path):
            feedback.reportError(
                f'Layer style file not found: {self.style_path}'
            )
            return

        message, ok = layer.loadNamedStyle(self.style_path)
        if not ok:
            feedback.reportError(
                f'Could not apply layer style: {message}'
            )
            return

        layer.triggerRepaint()


class PointSelectionTools:

    @staticmethod
    def getPluginVersion() -> str:
        """
        Returns the plugin version.
        """

        metadata = configparser.ConfigParser()
        metadata.read(os.path.join(os.path.dirname(__file__), "metadata.txt"))

        return metadata['general']['version']
    
    @staticmethod
    def getPluginName() -> str:
        """
        Returns the plugin name.
        """

        metadata = configparser.ConfigParser()
        metadata.read(os.path.join(os.path.dirname(__file__), "metadata.txt"))

        return metadata['general']['name']