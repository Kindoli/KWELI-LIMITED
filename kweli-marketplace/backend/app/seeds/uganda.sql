-- Uganda reference data. Districts and codes follow ISO 3166-2:UG.
-- Terego (created 2020) is not in the ISO list used, so it carries a KWELI code. Check the list against UBOS before launch.
-- Safe to run again: it adds what is missing and never changes a row that is already there.
INSERT INTO currencies VALUES ('UGX','Uganda shilling',0),('KES','Kenya shilling',2),('TZS','Tanzania shilling',2),('RWF','Rwanda franc',0),('USD','US dollar',2)
ON CONFLICT DO NOTHING;
INSERT INTO countries VALUES ('UG','Uganda','UGX','+256','Africa/Kampala',true),('KE','Kenya','KES','+254','Africa/Nairobi',false),('TZ','Tanzania','TZS','+255','Africa/Dar_es_Salaam',false),('RW','Rwanda','RWF','+250','Africa/Kigali',false)
ON CONFLICT DO NOTHING;
INSERT INTO regions (country_code,code,name) VALUES ('UG','UG-C','Central'),('UG','UG-E','Eastern'),('UG','UG-N','Northern'),('UG','UG-W','Western')
ON CONFLICT DO NOTHING;
INSERT INTO districts (region_id,code,name,slug,is_launch_area)
SELECT r.id, 'UG-'||v.code, v.name, lower(replace(v.name,' ','-')), v.name IN ('Kampala','Wakiso','Mukono')
FROM (VALUES
  ('314','Abim','UG-N'), ('301','Adjumani','UG-N'), ('322','Agago','UG-N'), ('323','Alebtong','UG-N'),
  ('315','Amolatar','UG-N'), ('324','Amudat','UG-N'), ('216','Amuria','UG-E'), ('316','Amuru','UG-N'),
  ('302','Apac','UG-N'), ('303','Arua','UG-N'), ('217','Budaka','UG-E'), ('218','Bududa','UG-E'),
  ('201','Bugiri','UG-E'), ('235','Bugweri','UG-E'), ('420','Buhweju','UG-W'), ('117','Buikwe','UG-C'),
  ('219','Bukedea','UG-E'), ('118','Bukomansimbi','UG-C'), ('220','Bukwo','UG-E'), ('225','Bulambuli','UG-E'),
  ('416','Buliisa','UG-W'), ('401','Bundibugyo','UG-W'), ('430','Bunyangabu','UG-W'), ('402','Bushenyi','UG-W'),
  ('202','Busia','UG-E'), ('221','Butaleja','UG-E'), ('119','Butambala','UG-C'), ('233','Butebo','UG-E'),
  ('120','Buvuma','UG-C'), ('226','Buyende','UG-E'), ('317','Dokolo','UG-N'), ('121','Gomba','UG-C'),
  ('304','Gulu','UG-N'), ('403','Hoima','UG-W'), ('417','Ibanda','UG-W'), ('203','Iganga','UG-E'),
  ('418','Isingiro','UG-W'), ('204','Jinja','UG-E'), ('318','Kaabong','UG-N'), ('404','Kabale','UG-W'),
  ('405','Kabarole','UG-W'), ('213','Kaberamaido','UG-E'), ('427','Kagadi','UG-W'), ('428','Kakumiro','UG-W'),
  ('237','Kalaki','UG-E'), ('101','Kalangala','UG-C'), ('222','Kaliro','UG-E'), ('122','Kalungu','UG-C'),
  ('102','Kampala','UG-C'), ('205','Kamuli','UG-E'), ('413','Kamwenge','UG-W'), ('414','Kanungu','UG-W'),
  ('206','Kapchorwa','UG-E'), ('236','Kapelebyong','UG-E'), ('335','Karenga','UG-N'), ('126','Kassanda','UG-C'),
  ('406','Kasese','UG-W'), ('207','Katakwi','UG-E'), ('112','Kayunga','UG-C'), ('433','Kazo','UG-W'),
  ('407','Kibaale','UG-W'), ('103','Kiboga','UG-C'), ('227','Kibuku','UG-E'), ('432','Kikuube','UG-W'),
  ('419','Kiruhura','UG-W'), ('421','Kiryandongo','UG-W'), ('408','Kisoro','UG-W'), ('434','Kitagwenda','UG-W'),
  ('305','Kitgum','UG-N'), ('319','Koboko','UG-N'), ('325','Kole','UG-N'), ('306','Kotido','UG-N'),
  ('208','Kumi','UG-E'), ('333','Kwania','UG-N'), ('228','Kween','UG-E'), ('123','Kyankwanzi','UG-C'),
  ('422','Kyegegwa','UG-W'), ('415','Kyenjojo','UG-W'), ('125','Kyotera','UG-C'), ('326','Lamwo','UG-N'),
  ('307','Lira','UG-N'), ('229','Luuka','UG-E'), ('104','Luweero','UG-C'), ('124','Lwengo','UG-C'),
  ('114','Lyantonde','UG-C'), ('336','Madi-Okollo','UG-N'), ('223','Manafwa','UG-E'), ('320','Maracha','UG-N'),
  ('105','Masaka','UG-C'), ('409','Masindi','UG-W'), ('214','Mayuge','UG-E'), ('209','Mbale','UG-E'),
  ('410','Mbarara','UG-W'), ('423','Mitooma','UG-W'), ('115','Mityana','UG-C'), ('308','Moroto','UG-N'),
  ('309','Moyo','UG-N'), ('106','Mpigi','UG-C'), ('107','Mubende','UG-C'), ('108','Mukono','UG-C'),
  ('334','Nabilatuk','UG-N'), ('311','Nakapiripirit','UG-N'), ('116','Nakaseke','UG-C'), ('109','Nakasongola','UG-C'),
  ('230','Namayingo','UG-E'), ('234','Namisindwa','UG-E'), ('224','Namutumba','UG-E'), ('327','Napak','UG-N'),
  ('310','Nebbi','UG-N'), ('231','Ngora','UG-E'), ('424','Ntoroko','UG-W'), ('411','Ntungamo','UG-W'),
  ('328','Nwoya','UG-N'), ('337','Obongi','UG-N'), ('331','Omoro','UG-N'), ('329','Otuke','UG-N'),
  ('321','Oyam','UG-N'), ('312','Pader','UG-N'), ('332','Pakwach','UG-N'), ('210','Pallisa','UG-E'),
  ('110','Rakai','UG-C'), ('429','Rubanda','UG-W'), ('425','Rubirizi','UG-W'), ('431','Rukiga','UG-W'),
  ('412','Rukungiri','UG-W'), ('435','Rwampara','UG-W'), ('111','Sembabule','UG-C'), ('232','Serere','UG-E'),
  ('426','Sheema','UG-W'), ('215','Sironko','UG-E'), ('211','Soroti','UG-E'), ('212','Tororo','UG-E'),
  ('113','Wakiso','UG-C'), ('313','Yumbe','UG-N'), ('330','Zombo','UG-N'), ('X-TEREGO','Terego','UG-N')
) AS v(code,name,region) JOIN regions r ON r.code = v.region
ON CONFLICT DO NOTHING;

INSERT INTO cities (district_id,name,slug)
SELECT d.id, v.name, lower(replace(v.name,' ','-')) FROM (VALUES
  ('Kampala','Kampala'),('Wakiso','Entebbe'),('Wakiso','Kira'),('Wakiso','Nansana'),('Wakiso','Makindye Ssabagabo'),('Mukono','Mukono'),
  ('Jinja','Jinja'),('Mbarara','Mbarara'),('Gulu','Gulu'),('Mbale','Mbale'),('Masaka','Masaka'),('Arua','Arua'),('Lira','Lira'),
  ('Soroti','Soroti'),('Hoima','Hoima'),('Kabarole','Fort Portal')
) AS v(district,name) JOIN districts d ON d.name = v.district
ON CONFLICT DO NOTHING;

-- Starting list for the launch area. Eddie to review: which places matter most to buyers is local knowledge.
INSERT INTO locations (district_id,city_id,name,slug,is_popular)
SELECT d.id, c.id, v.name, lower(replace(v.name,' ','-')), v.popular FROM (VALUES
  ('Kampala','Kampala','Kololo',true),
  ('Kampala','Kampala','Nakasero',true),
  ('Kampala','Kampala','Naguru',true),
  ('Kampala','Kampala','Bugolobi',true),
  ('Kampala','Kampala','Muyenga',true),
  ('Kampala','Kampala','Ntinda',true),
  ('Kampala','Kampala','Munyonyo',true),
  ('Kampala','Kampala','Buziga',false),
  ('Kampala','Kampala','Bukoto',false),
  ('Kampala','Kampala','Kisaasi',false),
  ('Kampala','Kampala','Makindye',false),
  ('Kampala','Kampala','Mbuya',false),
  ('Kampala','Kampala','Rubaga',false),
  ('Wakiso','Entebbe','Entebbe Town',true),
  ('Wakiso','Kira','Kira Town',true),
  ('Wakiso','Kira','Najjera',true),
  ('Wakiso','Kira','Namugongo',true),
  ('Wakiso','Kira','Kyaliwajjala',false),
  ('Wakiso','Nansana','Nansana Town',false),
  ('Wakiso','Makindye Ssabagabo','Lubowa',true),
  ('Wakiso','Makindye Ssabagabo','Seguku',false),
  ('Wakiso',NULL,'Kajjansi',false),
  ('Wakiso',NULL,'Gayaza',false),
  ('Wakiso',NULL,'Matugga',false),
  ('Wakiso',NULL,'Bulenga',false),
  ('Mukono','Mukono','Mukono Town',true),
  ('Mukono','Mukono','Seeta',false)
) AS v(district,city,name,popular) JOIN districts d ON d.name = v.district LEFT JOIN cities c ON c.name = v.city AND c.district_id = d.id
ON CONFLICT DO NOTHING;

INSERT INTO property_categories (code,parent_code,name,kind,sort_order) VALUES
  ('land',NULL,'Land','land',1),('home',NULL,'Homes','home',2)
ON CONFLICT DO NOTHING;
INSERT INTO property_categories (code,parent_code,name,kind,sort_order) VALUES
  ('residential_land','land','Residential land','land',1),('commercial_land','land','Commercial land','land',2),('agricultural_land','land','Agricultural land','land',3),('estate_plot','land','Plot in an estate','land',4),
  ('house','home','House','home',1),('apartment','home','Apartment','home',2),('townhouse','home','Townhouse','home',3),('villa','home','Villa','home',4)
ON CONFLICT DO NOTHING;

INSERT INTO amenities VALUES
  ('road_tarmac','Tarmac road access','both'),('road_murram','Murram road access','both'),('water','Piped water','both'),('borehole','Borehole','both'),('electricity','Grid electricity','both'),('solar','Solar power','home'),
  ('perimeter_wall','Perimeter wall','both'),('lake_view','Lake view','both'),('gated_community','Gated community','both'),('parking','Parking','home'),('garden','Garden','home'),('swimming_pool','Swimming pool','home'),
  ('staff_quarters','Staff quarters','home'),('generator','Backup generator','home'),('security','24-hour security','home'),('air_conditioning','Air conditioning','home'),('fibre','Fibre internet','home'),('lift','Lift','home')
ON CONFLICT DO NOTHING;


INSERT INTO platform_settings (key,value,description) VALUES
  ('sms_daily_limit','200','Most text messages the whole site may send in a day, because each one costs money'),
  ('terms_version','"draft"','Version of the terms people accept. Change it when a lawyer has approved the text'),
  ('privacy_version','"draft"','Version of the privacy notice people accept. Change it when a lawyer has approved the text'),
  ('listing_valid_days','90','Days before a listing must be reconfirmed'),
  ('seller_check_valid_days','365','Validity of Seller Verified (R8)'),
  ('document_check_valid_days','90','Validity of Documents Reviewed, counted from the registry search date (R8)'),
  ('inspection_valid_days','180','Validity of Independently Inspected (R8)'),
  ('min_listing_images','5','Photographs needed to submit'),
  ('max_listing_images','30','Largest number of photographs'),
  ('require_commission_agreement','true','Block publication without an active agreement (C18)'),
  ('max_active_featured','6','Featured slots available at once'),
  ('checklist_seller','[["id_match","Name and photograph match the identity document",true],["id_current","Identity document is in date",true],["business_registration","Business registration confirmed, if a business",false],["authority","Authority to act for the business or owner seen",false],["contact","Email and telephone confirmed",true],["licence","Licence recorded, if one applies",false]]','Seller checklist: code, text, mandatory'),
  ('checklist_document_review','[["search_obtained","Dated registry search obtained by KWELI or its partner",true],["owner_match","Registered owner matches the seller or a written authority",true],["parcel_match","Volume and folio, or block and plot, match across documents",true],["encumbrances","Mortgages, caveats and other entries recorded",true],["tenure_match","Tenure and any lease term match the listing",true],["survey_match","Survey plan is consistent with the title",false],["family_consent","Family consent question asked and answer recorded",true],["occupants","Occupants or tenants declared and recorded",true]]','Document checklist. A Ugandan lawyer must review it (L7, L10)'),
  ('checklist_inspection','[["position","Position recorded on site",true],["matches_listing","Property matches the listing",true],["photos","Dated photographs taken",true],["occupants_seen","Occupants, graves, structures or crops recorded",true],["access","Access route recorded",true],["boundary","Boundary marks looked for",false],["local_enquiry","Neighbours or local leaders asked about disputes",false]]','Inspection checklist')
ON CONFLICT DO NOTHING;
