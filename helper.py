__author__ = 'Mathias Gröbe'
__date__ = '2025-11-25'
__copyright__ = '(C) 2025 by Mathias Gröbe'

import os
import configparser

from qgis.core import (QgsCategorizedSymbolRenderer,
                       QgsProcessingLayerPostProcessorInterface)


class LayerStylePostProcessor(QgsProcessingLayerPostProcessorInterface):

    # Keep Python overrides alive until QGIS invokes the post-processor.
    _pending = set()

    def __init__(self, style_path, categorized_field=None):
        super().__init__()
        self.style_path = style_path
        self.categorized_field = categorized_field

    @classmethod
    def create(cls, style_path, categorized_field=None):
        processor = cls(style_path, categorized_field)
        cls._pending.add(processor)
        return processor

    def postProcessLayer(self, layer, context, feedback):
        try:
            self.applyStyle(layer, feedback)
        finally:
            self._pending.discard(self)

    def applyStyle(self, layer, feedback):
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

        if self.categorized_field is not None:
            renderer = layer.renderer()
            if not isinstance(renderer, QgsCategorizedSymbolRenderer):
                feedback.reportError(
                    'Could not set the style field: renderer is not categorized.'
                )
                return
            renderer.setClassAttribute(self.categorized_field)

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