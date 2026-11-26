from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data' / 'garbage_classification' / 'garbage_classification'
MODEL_DIR = ROOT / 'models'
REPORT_DIR = ROOT / 'reports'
CHECKPOINT = MODEL_DIR / 'waste_mobilenetv3.pth'

RECYCLING_GUIDES = {
    'battery': {
        'title': 'Batteries & Cells',
        'stream': 'Hazardous / E-Waste Drop-Off',
        'stream_type': 'hazardous',
        'bin_hint': 'Dedicated Battery / E-Waste Collection Point',
        'recyclability': 'Special Handling Required',
        'summary': 'Keep batteries strictly separate from household and curbside recycling bins. Tape exposed terminals where appropriate and take them to an authorised battery or e-waste collection point.',
        'prep_steps': [
            'Never place loose batteries in household trash or mixed recycling bins.',
            'Cover positive and negative terminals (especially on lithium, button-cell, or 9V batteries) with clear or electrical tape to prevent short circuits.',
            'Store used batteries in a cool, dry, non-metallic container until drop-off.',
            'Take them to a municipal e-waste facility, electronics store, or supermarket battery drop-off box.'
        ],
        'dos': [
            'Tape lithium-ion and 9V terminals before transport',
            'Drop off rechargeable, button-cell, and power-tool packs at certified e-waste points',
            'Check if damaged/swollen batteries require special hazardous-waste handling'
        ],
        'donts': [
            'Do not throw into regular trash or curbside recycling (compactor fire hazard)',
            'Do not puncture, crush, or incinerate batteries',
            'Do not store loose batteries jumbled together in metal tins'
        ],
        'reuse_tip': 'Switch high-drain devices (remotes, controllers, flashlights) to rechargeable NiMH batteries to cut single-use battery waste.',
        'impact': 'Proper battery recovery prevents compactor fires in collection vehicles and recovers valuable metals like lithium, cobalt, nickel, and zinc while keeping toxic electrolytes out of landfills.'
    },
    'biological': {
        'title': 'Biological / Organic Waste',
        'stream': 'Organic & Compost Stream',
        'stream_type': 'compost',
        'bin_hint': 'Green / Organic Wet-Waste Bin or Home Compost',
        'recyclability': 'Compostable',
        'summary': 'Place food scraps and garden trimmings in the wet/organic waste stream or compost them where local facilities or home composting are available.',
        'prep_steps': [
            'Separate organic scraps from plastic packaging, produce stickers, twist-ties, and rubber bands.',
            'Drain excess liquids from cooked food scraps to keep bins clean and reduce odor.',
            'Check local municipal rules before adding meat, dairy, or pet waste (often accepted in industrial composters, not backyard piles).',
            'Use a breathable compostable liner or bare bin lined with newspaper if permitted locally.'
        ],
        'dos': [
            'Fruit and vegetable peels, coffee grounds, tea leaves (without synthetic bags)',
            'Eggshells, yard trimmings, dry leaves, and untreated plant waste',
            'Soiled paper towels or uncoated paper napkins if accepted by your organics program'
        ],
        'donts': [
            'Do not mix in plastic bags, foil wrappers, or "biodegradable" plastics unless certified compostable by your facility',
            'Do not include treated/painted wood, cat litter, or synthetic wipes',
            'Do not contaminate dry paper/cardboard recycling with wet food waste'
        ],
        'reuse_tip': 'Kitchen vegetable trimmings and herb stems can be frozen and simmered into homemade broth before composting the leftover solids.',
        'impact': 'Diverting organics from landfills reduces methane emissions—a potent greenhouse gas—and converts nutrients back into fertile soil amendment.'
    },
    'brown-glass': {
        'title': 'Brown (Amber) Glass',
        'stream': 'Glass Recycling',
        'stream_type': 'recyclable',
        'bin_hint': 'Brown Glass Bank / Mixed Glass Bin',
        'recyclability': 'Infinitely Recyclable',
        'summary': 'Keep brown glass separate from other waste and avoid breaking it. Deposit clean bottles and jars into your local glass recycling bank or curbside glass bin.',
        'prep_steps': [
            'Empty contents completely and give bottles or jars a quick rinse.',
            'Remove metal caps, corks, and plastic screw lids (recycle metal lids separately where accepted).',
            'Keep bottles intact—broken glass is harder to sort by color and poses a safety risk to workers.',
            'Place in the dedicated brown/amber glass compartment at bottle banks, or your local glass bin.'
        ],
        'dos': [
            'Amber beverage bottles, beer bottles, and food jars',
            'Leave paper labels on—they burn off cleanly during furnace remelting',
            'Sort by color (brown/green/clear) when drop-off banks have separate chutes'
        ],
        'donts': [
            'Do not mix in drinking glasses, Pyrex/bakeware, ceramics, mirrors, or window glass',
            'Do not include light bulbs or laboratory glassware',
            'Do not bag glass in plastic bags inside recycling bins'
        ],
        'reuse_tip': 'Amber glass jars are ideal for storing light-sensitive pantry spices, dried herbs, or bulk grains.',
        'impact': 'Color-sorted amber glass melts directly into new amber containers with zero loss in purity or structural strength, saving raw sand and furnace energy.'
    },
    'green-glass': {
        'title': 'Green Glass',
        'stream': 'Glass Recycling',
        'stream_type': 'recyclable',
        'bin_hint': 'Green Glass Bank / Mixed Glass Bin',
        'recyclability': 'Infinitely Recyclable',
        'summary': 'Keep green glass separate and unbroken. Rinse empty bottles and use your local color-sorted glass bank or municipal glass collection service.',
        'prep_steps': [
            'Pour out any remaining beverage or oil and rinse lightly.',
            'Remove corks, foil neck wraps, and metal caps before placing in the glass stream.',
            'Avoid shattering bottles; handle carefully during transport to drop-off points.',
            'Use the green glass chute at bottle banks or follow local single-stream glass rules.'
        ],
        'dos': [
            'Green wine, sparkling water, olive oil, and beverage bottles',
            'Keep whole and unbagged for cleaner sorting',
            'Leave standard adhesive labels attached'
        ],
        'donts': [
            'Do not add ceramic dishes, porcelain, crystal, or heat-resistant ovenware',
            'Do not include broken mirror panes or window glass (different melting points)',
            'Do not leave corks or foil sleeves inside bottles'
        ],
        'reuse_tip': 'Clean tall green bottles make great zero-cost carafes, propagation vessels for plant cuttings, or decorative candle holders.',
        'impact': 'Recycling glass uses significantly less furnace energy than melting virgin silica sand, soda ash, and limestone, and cuts quarry mining.'
    },
    'white-glass': {
        'title': 'Clear (White) Glass',
        'stream': 'Glass Recycling',
        'stream_type': 'recyclable',
        'bin_hint': 'Clear Glass Bank / Mixed Glass Bin',
        'recyclability': 'Infinitely Recyclable',
        'summary': 'Keep clear glass separate from colored glass where color-sorting is used, avoid breaking it, and place clean jars and bottles in the glass recycling stream.',
        'prep_steps': [
            'Empty and rinse food jars (jam, sauces, pickles) so residue does not attract pests or contaminate batches.',
            'Take off metal twist-lids and plastic pour spouts; recycle metal lids separately if accepted.',
            'Keep clear glass separate from green/brown glass at color-separated bottle banks—even small amounts of colored glass tint recycled clear cullet.',
            'Place gently in the collection bin to keep pieces whole.'
        ],
        'dos': [
            'Clear food jars, condiment bottles, and clear beverage glass',
            'Rinse out thick sauces, oils, or honey before recycling',
            'Check local rules on whether metal lids go back on or stay separate'
        ],
        'donts': [
            'Do not mix in drinking tumblers, Pyrex, ceramics, porcelain, or bulbs',
            'Do not contaminate clear glass chutes with colored bottles',
            'Do not dispose of medical vials with leftover contents'
        ],
        'reuse_tip': 'Wide-mouth clear jars are endlessly reusable for overnight oats, bulk pantry storage, hardware sorting, and homemade pickles.',
        'impact': 'Clear glass cullet is in highest demand because it can be remade into transparent food-grade packaging over and over again.'
    },
    'cardboard': {
        'title': 'Cardboard & Corrugated Boxes',
        'stream': 'Dry Paper & Cardboard',
        'stream_type': 'recyclable',
        'bin_hint': 'Dry Recycling / Paper & Cardboard Bin',
        'recyclability': 'Widely Recyclable',
        'summary': 'Keep cardboard clean and dry, flatten boxes completely to save collection space, and place them in dry paper/cardboard recycling.',
        'prep_steps': [
            'Empty boxes completely and remove foam inserts, bubble wrap, and air pillows.',
            'Break down and flatten corrugated boxes so they stack neatly and fit inside bins without jamming.',
            'Tear off heavily grease-soaked or food-stained sections (e.g., oily pizza box bottoms) and compost or discard those separately.',
            'Keep out of rain—wet cardboard weakens fibers and can ruin an entire paper load.'
        ],
        'dos': [
            'Shipping boxes, cereal boxes, paperboard sleeves, and clean pizza box lids',
            'Standard packing tape and shipping labels can usually stay on',
            'Flatten large boxes or bundle neatly beside bins if oversized'
        ],
        'donts': [
            'Do not recycle grease-soaked, soggy, or food-caked cardboard',
            'Do not include waxed produce boxes or plastic-laminated drink cartons unless your city accepts cartons',
            'Do not leave polystyrene foam or plastic film inside boxes'
        ],
        'reuse_tip': 'Sturdy shipping boxes can be kept for moving, returns, drawer organizers, or sheet-mulching weeds in garden beds (remove tape first).',
        'impact': 'Cardboard fibers can be recycled multiple times into new boxes and paperboard, reducing virgin wood pulp demand and landfill volume.'
    },
    'clothes': {
        'title': 'Clothing & Textiles',
        'stream': 'Textile Reuse & Donation',
        'stream_type': 'reuse',
        'bin_hint': 'Charity Donation / Textile Recovery Bank',
        'recyclability': 'Reusable / Textile Recovery',
        'summary': 'Donate clean, wearable clothing to local charities or resale platforms. Send worn-out, unwearable textiles to dedicated textile recovery bins rather than household trash.',
        'prep_steps': [
            'Wash and thoroughly dry garments before donating or bagging for textile recycling.',
            'Sort items into two groups: wearable condition (for donation/thrift) and worn/torn condition (for fiber recycling).',
            'Seal textiles inside a clean bag when dropping at outdoor textile banks so rain and mildew cannot ruin them.',
            'Check retail take-back programs or municipal textile drop-off points for damaged fabrics.'
        ],
        'dos': [
            'Clean, dry shirts, pants, coats, and household linens for charity or resale',
            'Torn or stained cottons/denim taken to fiber-recycling textile banks (if dry and free of oil/chemicals)',
            'Pair matching items like socks or belted garments together'
        ],
        'donts': [
            'Do not drop off wet, moldy, or oil/paint-soaked rags in textile bins (contaminates the whole batch)',
            'Do not put clothes into standard curbside single-stream bins—fabrics tangle in sorting machinery',
            'Do not discard wearable clothing in general trash when local donation centers exist'
        ],
        'reuse_tip': 'Old cotton T-shirts make lint-free cleaning cloths, and damaged denim can be patched or repurposed into durable tote bags.',
        'impact': 'Extending the active life of garments or recovering fibers dramatically cuts water usage, textile dyeing pollution, and synthetic microfiber waste.'
    },
    'metal': {
        'title': 'Metal Cans & Scrap',
        'stream': 'Metal Recycling',
        'stream_type': 'recyclable',
        'bin_hint': 'Dry Recycling / Metal Scrap Collection',
        'recyclability': 'Infinitely Recyclable',
        'summary': 'Rinse food and drink cans, keep metal items loose and separate from residual trash, and route larger scrap metal to an authorised scrap or metal-recycling collection point.',
        'prep_steps': [
            'Empty and lightly rinse aluminum drink cans and steel food tins.',
            'Tuck sharp tin lids inside the can and gently pinch the rim closed for collector safety, or follow local rules.',
            'Scrunch clean aluminum foil into a golf-ball-sized sphere (small flat scraps get lost in sorting screens).',
            'Take bulky scrap metal, cookware, or wire to a scrap metal yard or civic amenity site—not curbside bins.'
        ],
        'dos': [
            'Aluminum beverage cans, steel/tin food cans, clean foil balls, and metal jar lids',
            'Empty aerosol cans ONLY if completely depressurized and accepted locally',
            'Sort ferrous/non-ferrous scrap at metal yards for bulk items'
        ],
        'donts': [
            'Do not put pressurized, half-full, or paint/chemical cans in household recycling',
            'Do not place sharp scrap metal, blades, or car parts in curbside bins',
            'Do not crush aluminum cans flat if your local MRF sorts 3D containers by shape (check local guidance)'
        ],
        'reuse_tip': 'Sturdy steel food tins with smoothed rims work well as desk organizers, paint-brush cups, or herb planters (punch drainage holes).',
        'impact': 'Metals can be remelted repeatedly without losing strength; recycling aluminum uses only a fraction of the electricity needed to refine raw bauxite ore.'
    },
    'paper': {
        'title': 'Paper & Print Media',
        'stream': 'Dry Paper Recycling',
        'stream_type': 'recyclable',
        'bin_hint': 'Dry Recycling / Clean Paper Stream',
        'recyclability': 'Widely Recyclable',
        'summary': 'Keep paper clean, dry, and uncontaminated by food or liquids, then place it into your dry paper recycling bin.',
        'prep_steps': [
            'Keep sheets flat or stacked and strictly dry—moisture degrades paper fibers quickly.',
            'Remove plastic window films from envelopes if required locally, plus spiral bindings or heavy clips.',
            'Keep shredded paper contained in a paper bag or check if your recycler accepts shreds (loose shreds scatter at sorting plants).',
            'Separate non-recyclable specialty papers like glossy thermal receipts or waxed food wraps.'
        ],
        'dos': [
            'Office paper, notebooks, newspapers, magazines, junk mail, and envelopes',
            'Paper bags and clean kraft wrapping paper',
            'Staples are generally fine—pulpers filter them out with magnets'
        ],
        'donts': [
            'Do not recycle thermal store receipts (often coated with BPA/BPS chemicals)',
            'Do not include tissues, used paper towels, or wet/greasy food wrappers',
            'Do not add foil-stamped, glittered, or plastic-laminated wrapping paper'
        ],
        'reuse_tip': 'Single-sided printed office sheets make great scratch pads for notes, shopping lists, or kids’ drawing paper before recycling.',
        'impact': 'Recycling clean paper saves trees, cuts pulping water and bleach consumption, and keeps organic carbon out of landfills.'
    },
    'plastic': {
        'title': 'Plastic Packaging & Items',
        'stream': 'Plastic Recycling (Check Resin Code)',
        'stream_type': 'check_local',
        'bin_hint': 'Dry Recycling Bin (Rigid #1, #2, #5 Usually Accepted)',
        'recyclability': 'Check Local Resin Rules',
        'summary': 'Empty and rinse rigid plastic containers, check the resin code (#1–#7) against local rules, and keep soft plastic films out of curbside bins unless collected separately.',
        'prep_steps': [
            'Empty liquids or food residue and give containers a quick rinse.',
            'Check the chasing-arrows resin number stamped on the bottom: #1 (PET) and #2 (HDPE) are most widely accepted, followed by #5 (PP).',
            'Leave plastic caps screwed onto empty bottles if your local program requests it (loose small caps fall through sorting screens).',
            'Never bag recyclables inside plastic grocery bags—keep items loose in the bin.'
        ],
        'dos': [
            'Water/soda bottles (#1 PET), milk jugs and detergent bottles (#2 HDPE), yogurt tubs (#5 PP) where accepted',
            'Return clean plastic shopping bags and stretch film to grocery-store film drop-offs',
            'Dry containers lightly so they do not soil nearby paper'
        ],
        'donts': [
            'Do not put plastic bags, bubble wrap, chip bags, or cling film in curbside bins (they jam sorting rollers)',
            'Do not include black plastic trays if your facility uses optical sorters (many cannot detect carbon-black pigment)',
            'Do not put PVC pipes, toys, or motor-oil jugs in household recycling'
        ],
        'reuse_tip': 'Refill durable pump dispensers and sturdy food tubs for workshop storage, travel bottles, or seedling pots instead of buying single-use organizers.',
        'impact': 'Sorting clean rigid plastics correctly avoids contaminating entire recycling bales, enabling bottles and jugs to be reprocessed into fibers, crates, and new containers.'
    },
    'shoes': {
        'title': 'Footwear & Shoes',
        'stream': 'Footwear Reuse & Recovery',
        'stream_type': 'reuse',
        'bin_hint': 'Shoe Donation / Brand Take-Back Program',
        'recyclability': 'Reusable / Specialty Recovery',
        'summary': 'Donate gently worn pairs to shelters or charities. For worn-out athletic or everyday shoes, use brand take-back or specialized footwear-grinding programs.',
        'prep_steps': [
            'Brush off mud and dirt and make sure shoes are completely dry.',
            'Tie laces together or band matching pairs so left and right shoes stay paired during sorting.',
            'Check condition honestly: intact soles and uppers go to charity; worn-out sneakers can go to athletic brand recycling drop-offs.',
            'Avoid tossing shoes into mixed curbside recycling—multi-material soles jam shredders.'
        ],
        'dos': [
            'Wearable sneakers, boots, sandals, and dress shoes tied in pairs for donation',
            'Worn athletic shoes dropped at specialty sneaker-recycling bins (grinded into track/turf surfacing)',
            'Remove custom orthotic insoles if you plan to reuse them'
        ],
        'donts': [
            'Do not place shoes in standard curbside plastic/paper/metal recycling bins',
            'Do not donate single unmatched shoes or moldy, disintegrating pairs to charities',
            'Do not leave footwear exposed to rain outside donation bins'
        ],
        'reuse_tip': 'A quick scrub, fresh insoles, or replacement laces can add months of life to scuffed everyday sneakers before retirement.',
        'impact': 'Footwear combines rubber, foam, leather, and synthetic textiles that take decades to break down in landfills—reuse or specialized grinding keeps those materials circulating.'
    },
    'trash': {
        'title': 'General Residual Waste',
        'stream': 'Residual / Non-Recyclable Waste',
        'stream_type': 'residual',
        'bin_hint': 'General Waste / Residual Landfill Bin',
        'recyclability': 'Non-Recyclable (Check First)',
        'summary': 'This category represents general residual waste that cannot be recovered through standard streams. Double-check for hidden recyclables or hazardous components before discarding.',
        'prep_steps': [
            'Verify the item is truly non-recyclable—separate any clean cardboard sleeves, glass jars, or aluminum parts first.',
            'Ensure NO batteries, electronics, vape pens, sharps, or chemicals are hidden inside mixed trash.',
            'Bag dusty, crumbly, or hygienic waste securely so it does not scatter during collection.',
            'Dispose in the general municipal residual bin according to local pickup guidelines.'
        ],
        'dos': [
            'Multi-layer foil/plastic snack wrappers, broken ceramics, used tissues, and mixed composite packaging',
            'Double-check whether parts of the item can be separated before binning',
            'Follow local rules for bulky items or construction debris'
        ],
        'donts': [
            'Do not toss batteries, light bulbs, paint, or e-waste into residual household trash',
            'Do not practice "wish-cycling" (putting unaccepted items into recycling bins contaminates clean loads)',
            'Do not discard reusable household goods without checking local donation options'
        ],
        'reuse_tip': 'When an item regularly ends up as residual trash, look for refillable, concentrated, or single-material alternatives on your next purchase.',
        'impact': 'Keeping non-recyclable items out of recycling bins prevents "wish-cycling" contamination—which can cause whole truckloads of otherwise good recyclables to be rejected.'
    }
}

RECOMMENDATIONS = {key: guide['summary'] for key, guide in RECYCLING_GUIDES.items()}


def load_metadata():
    path = MODEL_DIR / 'metadata.json'
    if not path.exists():
        raise FileNotFoundError('Trained model not found. Run: python train.py')
    return json.loads(path.read_text(encoding='utf-8'))


def load_classification_report():
    path = REPORT_DIR / 'classification_report.json'
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding='utf-8'))
