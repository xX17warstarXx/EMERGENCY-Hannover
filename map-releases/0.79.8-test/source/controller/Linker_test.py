from pathlib import Path
from tempfile import TemporaryDirectory
import install
import xml.etree.ElementTree as ET
with TemporaryDirectory() as tmp:
    p=Path(tmp)/'game_plugin.vcxproj'
    group='<ItemDefinitionGroup><ClCompile><PreprocessorDefinitions>SDK;%(PreprocessorDefinitions)</PreprocessorDefinitions></ClCompile><Link><AdditionalDependencies>qsf.lib;%(AdditionalDependencies)</AdditionalDependencies></Link></ItemDefinitionGroup>'
    p.write_text('<Project>'+group+group+'</Project>',encoding='utf-8')
    install.configure_linker(p)
    root=ET.parse(p)
    for group in root.findall('ItemDefinitionGroup'):
        assert group.find('ClCompile/PreprocessorDefinitions').text=='BOOST_ALL_NO_LIB;BOOST_ERROR_CODE_HEADER_ONLY;SDK;%(PreprocessorDefinitions)'
        assert group.find('Link/AdditionalDependencies').text=='qsf_logic.lib;qsf.lib;%(AdditionalDependencies)'
    assert len(root.findall('ItemDefinitionGroup'))==2
print('SDK linker configuration: both configurations retain existing dependencies and disable Boost autolink')
