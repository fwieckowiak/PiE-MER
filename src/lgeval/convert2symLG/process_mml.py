# -*- coding: utf-8 -*-
"""
Created on Sun Mar 24 15:25:04 2019
Preprocess MathMl files to be rendered to LG
@author: mahshad

"""
from bs4 import BeautifulSoup
import numpy as np
import sys
import os

from xml.etree import ElementTree as ET

def check_tags(tagList):
    for tag in tagList:
        if tag not in ['mrow','mi','mo','mn','msup','msub','mfrac','msqrt',
                       'mroot','msubsup','munder', 'mover', 'munderover',
                       'mtd', 'mtable', 'mtr']: 
                       
            print ('**** WARNING: unkown tag is detected:', tag)



def remove_unknown_tags(mml):
    valid=['mrow','mi','mo','mn','msup','msub','mfrac','msqrt',
                       'mroot','msubsup','munder', 'mover', 'munderover',
                       'mtd', 'mtable', 'mtr','semantics','mtext']   
    invalid=[]
    for subtree in mml.findChildren(): 
        tag=subtree.name
        if tag not in valid:
            invalid.append(tag)
    print('invalid tags found', invalid)

    #check if semantics exist
    #new_mml=mml.findChildren()[1] if 'semantics' in invalid else mml
    new_mml=mml
    for tag in invalid:
        for item in new_mml.select(tag):
            item.decompose()
            
    return new_mml

# normalize symbols and add ID
def add_ID(mml):
    
    for count, subtree in enumerate(mml.findAll()):
        norm_label=normalizeSymbol(subtree.text)
        #print(subtree.name)
        #Add tags
        if subtree.name in ['mi','mo','mn']:
            subtree['xml:id']=str(norm_label)+'_'+str(count)
 
        elif subtree.name in ['mfrac','mroot','msqrt','mtr','mtable','mtd']:
            subtree['xml:id']='_'+str(count)
    return mml

def remove_mstyle(mml):
    #if you find mstyletag, remove the tag but keep the children
    for mstyle in mml.find_all('mstyle'):
        mstyle.unwrap()
    return mml

def remove_mpadded(mml):
    for mpadded in mml.find_all('mpadded'):
        mpadded.unwrap()
    return mml
    
from xml.etree import ElementTree as ET




def add_mrow(mml):
    # Create a new mrow element
    new_mrow = BeautifulSoup('<mrow></mrow>', 'lxml').mrow
    
    # Get all children of the input mml (the entire MathML content)
    children = mml.find_all(recursive=False)
    
    # Append each child to the new mrow
    for child in children:
        new_mrow.append(child)
    
    # Clear the original mml and replace it with the new mrow
    mml.clear()  # Clear all contents of mml
    mml.append(new_mrow)  # Add the new mrow to mml
    
    return mml


def convert_mfenced(mml):
    for mfenced in mml.find_all('mfenced'):
        open_delim = mfenced.get('open', '(')
        close_delim = mfenced.get('close', ')')
        separators = mfenced.get('separators',  ",")
        
        # Get the children inside mfenced (the enclosed content)
        children = mfenced.find_all(recursive=False)
        
        # Create the new structure
        new_content = BeautifulSoup('<mrow></mrow>', 'lxml').mrow
        
        # Add the opening delimiter as a <mo> element
        open_mo = BeautifulSoup('<mo>{}</mo>'.format(open_delim), 'lxml').mo
        new_content.append(open_mo)
        
        # Add children separated by the proper operator if separators exist
        for i, child in enumerate(children):
            new_content.append(child)
            if separators and i < len(children) - 1:
                sep_mo = BeautifulSoup('<mo>{}</mo>'.format(separators[i] if i < len(separators) else separators[-1]), 'lxml').mo
                new_content.append(sep_mo)
        
        # Add the closing delimiter as a <mo> element
        close_mo = BeautifulSoup('<mo>{}</mo>'.format(close_delim), 'lxml').mo
        new_content.append(close_mo)
        
        # Replace the mfenced with the new mrow
        mfenced.replace_with(new_content)
    
    return mml

#return mathml unicodes into latex labels
def normalizeSymbol(label):
    ori_label = label
    if label in ['rightarrow', 'sum', 'int', 'pi', 'leq', 'sin','cos','tan', 'lim',
                 'geq', 'infty', 'prime', 'times','alpha', 'beta','pm','log','}','{']:
        
        return '\\'+label
    
    if label == '÷': label= '\\div'
    if label == '×': label= '\\times'
    if label == '±': label= '\\pm'    
    if label == '∑': label= '\\sum'
    if label == 'π': label= '\\pi'
    if label == '∫': label= '\\int'        
    if label == 'θ': label= '\\theta'
    if label == '∞': label= '\\infty'
    if label == '…': label= '\\ldots' 
    if label == 'β': label= '\\beta'        
    if label == '→': label= '\\rightarrow'
    if label == '≤': label= '\\leq'
    if label == '≥': label= '\\geq' 
    if label == '<': label= '\\lt'        
    if label == '>': label= '\\gt'
    #if label == '=': label= '\\eq'    
    if label == 'σ': label= '\\sigma'     
    if label == 'ϕ': label= '\\phi'     
    if label == '′': label= '\\prime'     
    if label == 'Γ': label= '\\gamma' 
    if label == 'γ': label= '\\gamma'     
    if label == 'μ': label= '\\mu'     
    if label == 'λ': label= '\\lambda'     
    if label == 'Δ': label= '\\Delta'     
    if label == '∃': label= '\\exists'     
    if label == '∀': label= '\\forall'     
    if label == '∈': label= '\\in'  
    if label == '∂': label= '\\partial'     
    if label == '≠': label= '\\neq'   
    if label == 'α': label= '\\alpha'     
    if label == '−': label= '-'     
    #else keep the label as it is; even if it is a html tag do NOT render it as a character
    #else retrun the html code of the char 
    
    if ori_label == label:
        def convert_to_html_entities(text):
            return ''.join(f'#{ord(char)};' if ord(char) > 127 else char for char in text)

        label = convert_to_html_entities(label)
    
    return label

def build_seg_unit(c1,label,c2,ID):
    
    norm_label=normalizeSymbol(label)
    unit=""" <traceGroup xml:id="%d">
    <annotation type="truth">%s</annotation>
	<traceView traceDataRef="%d"/>
    <annotationXML href="%s"/>
	</traceGroup>\n""" % (c1,norm_label,c2,ID) 
             
    return unit


def write_mml(mml,filename,outdir):
    filename=filename.split('.')[0]
    
    inkml_tags="""<ink xmlns="http://www.w3.org/2003/InkML">
    <annotation type="UI">%s</annotation>
    <annotationXML type="truth" encoding="Content-MathML">
    <math xmlns='http://www.w3.org/1998/Math/MathML'>
    """%filename
    
    node_tags=['mi','mo','mn']#'mtr','mtable','mtd'] 
    #'mfrac','mroot','msqrt']
    
    #check if semantics exist
    new_mml=mml.findChildren()[1] if 'semantics' in str(mml.findChildren()[0]) else mml.findChildren()[0]    
                   
    with open(outdir+filename+'.inkml','w') as f:
        f.write(inkml_tags)
        f.write(str(new_mml)+'\n')
        f.write('</math>\n</annotationXML>\n')
        #add groupings
        f.write('<traceGroup xml:id="0">\n<annotation type="truth">Segmentation</annotation>\n')

        nodes=mml.findAll(node_tags)
             
        for i,subtree in enumerate(nodes):
            t1=build_seg_unit(i+1,subtree.text,i,subtree['xml:id'])          
            f.write(t1)

        count=len(nodes)
        for i,subtree in enumerate(mml.findAll('mfrac')):
            t2=build_seg_unit(count+1,'-',count,subtree['xml:id']) 
            count=count+1                    
            f.write(t2)

        for i,subtree in enumerate(mml.findAll(['mroot','msqrt'])):
            t3=build_seg_unit(count+1,'\sqrt',count,subtree['xml:id'])
            count=count+1                    
            f.write(t3)
    
        f.write('</traceGroup>\n</ink>')
    f.close()

from bs4 import BeautifulSoup, Tag

def deal_with_prescript(soup, mml):
    """mml = soup('math')[0], soup = BeautifulSoup(...).
       Returns the SAME TYPE: a Tag <math> with mmultiscripts fixed.
    """

    for mm in mml.find_all("mmultiscripts"):
        children = mm.find_all(recursive=False)
        if not children:
            continue

        # find mprescripts
        pres_idx = None
        for i, c in enumerate(children):
            if getattr(c, "name", None) == "mprescripts":
                pres_idx = i
                break

        base = children[0]

        post = children[1:pres_idx] if pres_idx is not None else children[1:]
        pre  = children[pres_idx+1:] if pres_idx is not None else []

        def is_none(n):
            return getattr(n, "name", None) == "none"

        def to_pairs(lst):
            out = []
            i = 0
            while i < len(lst):
                a = lst[i]
                b = lst[i+1] if i+1 < len(lst) else soup.new_tag("none")
                out.append((a, b))
                i += 2
            return out

        post_pairs = to_pairs(post)
        pre_pairs  = to_pairs(pre)

        def wrap_pair(base_node, sub, sup):
            sub_none = is_none(sub)
            sup_none = is_none(sup)

            if not sub_none and not sup_none:
                t = soup.new_tag("msubsup")
                t.append(base_node)
                t.append(sub)
                t.append(sup)
                return t
            if not sub_none:
                t = soup.new_tag("msub")
                t.append(base_node)
                t.append(sub)
                return t
            if not sup_none:
                t = soup.new_tag("msup")
                t.append(base_node)
                t.append(sup)
                return t
            return base_node

        # prescripts → empty base
        pres_wrapper = None
        if pre_pairs:
            empty = soup.new_tag("mo")
            #put a space in mtext to avoid empty tag
            empty.string = " "

            cur = empty
            for sub, sup in pre_pairs:
                cur = wrap_pair(cur, sub, sup)
            pres_wrapper = cur

        # postscripts → wrap original base
        cur_base = base
        for sub, sup in post_pairs:
            cur_base = wrap_pair(cur_base, sub, sup)

        # final node (inside the same <math>)
        container = soup.new_tag("mrow")
        if pres_wrapper is not None:
            container.append(pres_wrapper)
        container.append(cur_base)

        mm.replace_with(container)

    # RETURN EXACT SAME TYPE AS INPUT
    return mml



if __name__=='__main__':
   
    '''
    Usage: process_mml.py file.mml outdir
           process_mml.py folder outdir

    Example: Python3 process_mml.py 'im2Markup_results/gtMML/573d26461e.mml' 'examples/'

    '''	
    if len(sys.argv) < 2:
        print('usage: process_mml.py file.mml outdir')
        print('       process_mml.py folder outdir')
        exit()
    else:
        if sys.argv[2][-1] != os.sep: sys.argv[2] += os.sep
        outDir=sys.argv[2]	
        if os.path.isfile(sys.argv[1]):
            FILES = [sys.argv[1]]
        else:
            from glob import glob
            if sys.argv[1][-1] != os.sep: sys.argv[1] += os.sep
            FILES = glob(sys.argv[1]+os.sep+"*.mml")

    print ('*** converting %d files *******'%len(FILES))
    for mmlPath in FILES: 
    #mmlPath='im2Markup_results/gtMML/573d26461e.mml'
        name=mmlPath.split('/')[-1]
        #print(name)
        soup = BeautifulSoup(open(mmlPath),'lxml')
        #remove mfcened
        if soup('math'):
            body=soup('math')[0]
            #mremoving mfenced
            print(name)
            print("*"*20)
            print('before mstyle and mpadded and mrow')
            print(body)
            body=remove_mstyle(body)
            body = remove_mpadded(body)
            print('after mstyle and mpadded')
            print("before mrow and prescript")
            print(body)
            body = deal_with_prescript(soup, body)
            print("after prescript")
            print(body)
            print("SALUT"*10)
            body = add_mrow(body)
            print('after mstyle and mpadded and mrow')
            print(body)
            
            print("before mfenced")
            print(body)
            body=convert_mfenced(body)
            print('after mfenced')
            print(body)
            print("*"*20)
            
            print("*"*20)
            clean_mml=remove_unknown_tags(body)
            id_mml=add_ID(clean_mml)
            try:
                write_mml(id_mml,name,outDir)
            except Exception as e:
                print('error in writing: ',name)
                print('clean mml: ',clean_mml)
                print('id mml: ',id_mml)
                print('error: ',e)
                #stop the process
                #save the name in a txt : error_files.txt
                with open('error_files.txt','a') as f:
                    f.write(name+'\n')
                    
                
        else: 
            print('math tag not found for: ',name)
            continue
            
    #print(str(clean))
    
 
