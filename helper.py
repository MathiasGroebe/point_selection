__author__ = 'Mathias Gröbe'
__date__ = '2025-11-25'
__copyright__ = '(C) 2025 by Mathias Gröbe'

import os
import configparser
from operator import attrgetter

from qgis.core import (QgsCategorizedSymbolRenderer, QgsVariantUtils,
                       QgsProcessingLayerPostProcessorInterface)

class GridPoint:
  def __init__(self, pointID, gridID, pointValue, rank):
    self.pointID = pointID
    self.gridID = gridID
    self.pointValue = pointValue
    self.rank = rank
    
  def __repr__(self):
    rep = 'Point(' + str(self.pointID) + ', ' + str(self.gridID) + ', ' + str(self.pointValue) + ', ' + str(self.rank) +')\n'
    return rep

def rankPoints(point_list, desc):
    rank = 1
    grid = 0
    ranked_list = sorted(point_list, key=attrgetter('gridID', 'pointValue'), reverse = desc)
    for point in ranked_list:
        if point.gridID == -1:
            point.rank = -1
        else:
            if grid == point.gridID:
                point.rank = rank
                rank = rank + 1
            else:
                grid = point.gridID
                rank = 1
                point.rank = rank
                rank = rank + 1
            
    return ranked_list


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