# Tra thuật ngữ FIBO cho ontology của FinKG-VN (D93 (gy))

Nguồn: FIBO thẻ `master_2026Q3` (GitHub `edmcouncil/fibo`) và OMG Commons / LCC từ omg.org (không ghim theo thẻ). Tiền tố: `F:` = `https://spec.edmcouncil.org/fibo/ontology/`, `C:` = `https://www.omg.org/spec/Commons/`, `L:` = `https://www.omg.org/spec/LCC/`. Chỉ ghi điều đọc được trong tệp đã tải.

## F01: Người (cá nhân giữ chức)

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:FND/AgentsAndPeople/People/Person` | class | exact | không | Release | individual human being, with consciousness of self |
| `F:BE/LegalEntities/LegalPersons/LegallyCompetentNaturalPerson` | class | narrower | không | Release | person who is considered competent, under the circumstances, to enter into a contract, conduct business, or participate in other activities that generally require the mental ability to understand problems and make decisions on his or her own behalf |

- `F:FND/AgentsAndPeople/People/Person`: cha = ['C:PartiesAndSituations/Party']; domain = -; range = -. Lớp Person của FIBO trùng nghĩa với nút Person của ta (cá nhân, không phải vai trò).
- `F:BE/LegalEntities/LegalPersons/LegallyCompetentNaturalPerson`: cha = ['F:FND/AgentsAndPeople/People/Person', 'C:Organizations/LegalPerson']; domain = -; range = -. Chỉ là người có năng lực hành vi; hẹp hơn Person, ta không cần phân biệt.

Không tìm thấy: (không có)

## F02: Chủ tịch hội đồng quản trị; quan hệ 'là chủ tịch của'

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/OwnershipAndControl/Executives/BoardMember` | class | broader | có | Release | party that has fiduciary responsibility with respect to the organization, including but not limited to determining and executing corporate policy |
| `F:BE/OwnershipAndControl/Executives/isDirectorOf` | object_property | broader | không | Release | indicates the organization that the board member oversees |
| `F:BE/OwnershipAndControl/Executives/hasDirector` | object_property | broader | không | Release | indicates a member of the board of directors of the organization |
| `F:BE/OwnershipAndControl/Executives/BoardOfDirectors` | class | related | có | Release | group of people comprising the governing body of an organization that has the authority to set organizational strategy and policies as well as to select and, to some degree manage, leadership |
| `F:BE/OwnershipAndControl/Executives/BoardMembership` | class | related | không | Release | situation relating an individual member of the board of directors to the organization |

- `F:BE/OwnershipAndControl/Executives/BoardMember`: cha = ['C:Organizations/OrganizationMember', 'C:BusinessAuthorizations/LegallyDelegatedAuthority', 'C:BusinessAuthorizations/ResponsibleParty']; domain = -; range = -. Thành viên hội đồng quản trị (vai trò); chủ tịch là trường hợp riêng, FIBO không có lớp chủ tịch.
- `F:BE/OwnershipAndControl/Executives/isDirectorOf`: cha = ['F:FND/OwnershipAndControl/Control/isPartyControlling']; domain = F:BE/OwnershipAndControl/Executives/BoardMember; range = F:BE/OwnershipAndControl/ControlParties/ControlledParty. Quan hệ 'là thành viên HĐQT của' tổng quát hơn chairman_of; chiều BoardMember → tổ chức.
- `F:BE/OwnershipAndControl/Executives/hasDirector`: cha = ['F:FND/OwnershipAndControl/Control/hasControllingParty']; domain = F:BE/OwnershipAndControl/ControlParties/ControlledParty; range = F:BE/OwnershipAndControl/Executives/BoardMember. Nghịch đảo của isDirectorOf (tổ chức → thành viên HĐQT).
- `F:BE/OwnershipAndControl/Executives/BoardOfDirectors`: cha = ['F:BE/OwnershipAndControl/ControlParties/EntityControllingParty']; domain = -; range = -. Bản thân hội đồng quản trị (nhóm), không phải chức chủ tịch.
- `F:BE/OwnershipAndControl/Executives/BoardMembership`: cha = ['F:FND/OwnershipAndControl/Control/Control']; domain = -; range = -. Tình huống nối thành viên với tổ chức; dùng được nếu cần cụ thể hóa chức danh theo thời gian.

Không tìm thấy: Chairman; ChairOfTheBoard; ChairPerson; hasChair; isChairOf (không có thuật ngữ nào trong các mô-đun đã tải; chỉ thấy từ 'chairman' trong explanatoryNote của ChiefExecutiveOfficer)

## F03: Người đứng đầu điều hành (tổng giám đốc); quan hệ 'là CEO của'

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/OwnershipAndControl/Executives/ChiefExecutiveOfficer` | class | close | có | Release | top corporate officer responsible for an organization's overall operations and performance |
| `F:BE/OwnershipAndControl/Executives/isOfficerOf` | object_property | broader | không | Release | indicates the organization that the person has some authority over and managerial responsibility for |
| `F:BE/OwnershipAndControl/Executives/hasCorporateOfficer` | object_property | broader | không | Release | indicates an officer of the organization |
| `F:BE/OwnershipAndControl/Executives/CorporateOfficer` | class | broader | có | Release | high-level management executive of a corporation or other organization, hired by the board of directors or the business owner(s), charged with certain operational responsibilities, and who has the authority to act on behalf of the organization, including the authority to enter into contracts on behalf of the organization |
| `F:BE/OwnershipAndControl/Executives/Executive` | class | broader | có | Release | person appointed and given the responsibility to manage the affairs of an organization and the authority to make decisions within specified role-specific boundaries |

- `F:BE/OwnershipAndControl/Executives/ChiefExecutiveOfficer`: cha = ['F:BE/OwnershipAndControl/Executives/PrincipalParty', 'F:BE/OwnershipAndControl/Executives/CorporateOfficer', 'F:BE/OwnershipAndControl/Executives/ExecutiveBoardMember']; domain = -; range = -. CEO = 'top corporate officer responsible for an organization's overall operations and performance'; khớp ý ceo_of; ta còn tính phó tổng giám đốc phụ trách điều hành khi không có tổng giám đốc, nên chỉ close.
- `F:BE/OwnershipAndControl/Executives/isOfficerOf`: cha = ['F:FND/OwnershipAndControl/Control/isPartyControlling']; domain = F:BE/OwnershipAndControl/Executives/CorporateOfficer; range = F:BE/OwnershipAndControl/ControlParties/ControlledParty. Quan hệ 'là cán bộ điều hành của', tổng quát hơn ceo_of; chiều người → tổ chức.
- `F:BE/OwnershipAndControl/Executives/hasCorporateOfficer`: cha = ['F:FND/OwnershipAndControl/Control/hasControllingParty']; domain = F:BE/OwnershipAndControl/ControlParties/ControlledParty; range = F:BE/OwnershipAndControl/Executives/CorporateOfficer. Nghịch đảo của isOfficerOf (tổ chức → cán bộ điều hành).
- `F:BE/OwnershipAndControl/Executives/CorporateOfficer`: cha = ['F:BE/OwnershipAndControl/Executives/Executive', 'F:BE/OwnershipAndControl/Executives/Signatory', 'C:Organizations/OrganizationMember']; domain = -; range = -. Cán bộ điều hành cấp cao nói chung; CEO là lớp con.
- `F:BE/OwnershipAndControl/Executives/Executive`: cha = ['C:BusinessAuthorizations/LegallyDelegatedAuthority']; domain = -; range = -. Lớp trên của CorporateOfficer.

Không tìm thấy: hasOfficer; isChiefExecutiveOf; hasCEO (không có thuộc tính riêng cho CEO)

## F04: Hãng kiểm toán; quan hệ 'được kiểm toán bởi'

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/OwnershipAndControl/Executives/Auditor` | class | close | có | Release | party qualified and authorized to review and verify the accuracy of financial records and ensure that companies comply with tax laws |
| `F:BE/OwnershipAndControl/Executives/ExternalAuditor` | class | close | có | Release | independent party qualified and authorized to examine and report on the accuracy of financial records and ensure that companies comply with tax laws |
| `F:BE/OwnershipAndControl/Executives/InternalAuditor` | class | related | có | Release | employee who is qualified and authorized to review and verify the accuracy of financial records and evaluate internal controls and compliance |
| `C:BusinessAuthorizations/hasAuthorizedParty` | object_property | related | không | not_declared | indicates the party (role) that is endorsed, enabled, empowered, or otherwise permitted to do something in the situation |

- `F:BE/OwnershipAndControl/Executives/Auditor`: cha = ['C:BusinessAuthorizations/AuthorizedParty']; domain = -; range = -. Bên 'qualified and authorized to review and verify the accuracy of financial records'; là vai trò (con của AuthorizedParty), có thể là cá nhân hoặc hãng; ta mô hình hóa thành nút hãng.
- `F:BE/OwnershipAndControl/Executives/ExternalAuditor`: cha = ['F:BE/OwnershipAndControl/Executives/Auditor']; domain = -; range = -. Kiểm toán độc lập bên ngoài, đúng với hãng kiểm toán của BCTC; vẫn là vai trò.
- `F:BE/OwnershipAndControl/Executives/InternalAuditor`: cha = ['F:FND/Organizations/FormalOrganizations/Employee', 'F:BE/OwnershipAndControl/Executives/Auditor']; domain = -; range = -. Kiểm toán nội bộ, không dùng cho audited_by; ghi để loại.
- `C:BusinessAuthorizations/hasAuthorizedParty`: cha = ['C:PartiesAndSituations/hasUndergoer']; domain = C:BusinessAuthorizations/Authorization; range = C:BusinessAuthorizations/AuthorizedParty. Chỉ là quan hệ chung của tình huống Authorization; FIBO không có thuộc tính hasAuditor/isAuditedBy riêng (không có domain/range nối Auditor với tổ chức được kiểm toán).

Không tìm thấy: isAuditedBy; hasAuditor; AuditFirm; isAuditorOf

## F05: Công ty con; quan hệ 'là công ty con của' (con → mẹ)

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/OwnershipAndControl/CorporateControl/Subsidiary` | class | close | có | Release | legal entity that is entirely or majority owned and controlled by another legal entity |
| `F:BE/OwnershipAndControl/CorporateControl/isSubsidiaryOf` | object_property | close | không | Release | is controlled directly, or indirectly through one or more intermediaries and owned at least 50 percent by |
| `F:BE/OwnershipAndControl/CorporateControl/hasSubsidiary` | object_property | close | không | Release | relates a legal entity to another organization that it owns at least 50 percent of |
| `F:BE/OwnershipAndControl/CorporateControl/isParentCompanyOf` | object_property | close | không | Release | indicates a controlled affiliate that it owns at least 50 percent of |
| `F:BE/OwnershipAndControl/CorporateControl/isWhollyOwnedBy` | object_property | narrower | không | Release | relates a legal entity to a party that has 100 percent ownership and control over it |
| `F:BE/OwnershipAndControl/CorporateControl/ControlledAffiliate` | class | broader | có | Release | controlled party in an affiliation situation |

- `F:BE/OwnershipAndControl/CorporateControl/Subsidiary`: cha = ['F:BE/OwnershipAndControl/CorporateControl/ControlledAffiliate']; domain = -; range = -. Lớp Subsidiary là vai trò (con của ControlledAffiliate ⊑ Affiliate ⊑ PartyRole) và định nghĩa gắn với 'entirely or majority owned and controlled'; khớp ý ngoại trừ ngưỡng sở hữu.
- `F:BE/OwnershipAndControl/CorporateControl/isSubsidiaryOf`: cha = ['F:BE/OwnershipAndControl/CorporateControl/hasControllingAffiliate']; domain = F:BE/OwnershipAndControl/CorporateControl/Subsidiary; range = F:BE/OwnershipAndControl/CorporateControl/ControllingAffiliate. Chiều con → mẹ giống subsidiary_of; định nghĩa nêu 'owned at least 50 percent', mâu thuẫn với quy ước của ta (FPT 45,66% FTEL vẫn là công ty con theo kế toán).
- `F:BE/OwnershipAndControl/CorporateControl/hasSubsidiary`: cha = []; domain = C:Organizations/LegalEntity; range = F:BE/OwnershipAndControl/CorporateControl/Subsidiary. Chiều mẹ → con; định nghĩa 'owns at least 50 percent of'.
- `F:BE/OwnershipAndControl/CorporateControl/isParentCompanyOf`: cha = ['F:BE/OwnershipAndControl/CorporateControl/isControllingAffiliateOf']; domain = F:BE/OwnershipAndControl/CorporateControl/ControllingAffiliate; range = F:BE/OwnershipAndControl/CorporateControl/Subsidiary. Nghịch đảo của isSubsidiaryOf.
- `F:BE/OwnershipAndControl/CorporateControl/isWhollyOwnedBy`: cha = []; domain = C:Organizations/LegalEntity; range = F:BE/OwnershipAndControl/CorporateControl/TotalControllingInterestParty. Hẹp hơn: sở hữu 100%.
- `F:BE/OwnershipAndControl/CorporateControl/ControlledAffiliate`: cha = ['F:BE/OwnershipAndControl/ControlParties/ControlledParty', 'F:BE/OwnershipAndControl/CorporateControl/Affiliate']; domain = -; range = -. Lớp cha của Subsidiary: bên bị kiểm soát trong một quan hệ liên kết, không nêu ngưỡng sở hữu.

Không tìm thấy: WhollyOwnedSubsidiary; MajorityOwnedSubsidiary

Ghi chú nguyên văn (explanatoryNote / skos:note):
- `F:BE/OwnershipAndControl/CorporateControl/Subsidiary`: A subsidiary is a separate, distinct legal entity from its parent company(ies) for the purposes of taxation, regulatory compliance, and with respect to liability.

## F06: Công ty liên kết (ảnh hưởng đáng kể), liên doanh

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/OwnershipAndControl/CorporateControl/Affiliate` | class | broader | có | Release | party that is related to a legal entity, directly, or indirectly through one or more intermediaries, and controls, or is controlled by, or is under common control with that entity, typically determined by the degree of ownership |
| `F:BE/OwnershipAndControl/CorporateControl/isAffiliateOf` | object_property | broader | không | Release | relates a party which directly, or indirectly through one or more intermediaries, controls, or is controlled by, or is under common control by another party to that party |
| `F:BE/OwnershipAndControl/CorporateControl/hasAffiliate` | object_property | broader | không | Release | has a party which directly, or indirectly through one or more intermediaries, controls, or is controlled by, or is under common control with the company |
| `F:BE/OwnershipAndControl/CorporateControl/SignificantShareholder` | class | related | có | Release | party that owns a significant voting stake in an organization that is less than 50 percent but greater than some threshold |
| `F:BE/LegalEntities/FormalBusinessOrganizations/JointVenture` | class | narrower | không | Release | legal entity that is formed between parties that pool their resources for the purpose of accomplishing a specific task but otherwise retain their distinct identities |
| `F:BE/OwnershipAndControl/CorporateControl/JointVenturePartner` | class | related | có | Release | party that shares capital, technology, human resources, risks, and benefits of an entity under shared control |

- `F:BE/OwnershipAndControl/CorporateControl/Affiliate`: cha = ['C:PartiesAndSituations/PartyRole']; domain = -; range = -. Rộng hơn associate_of: bên liên quan trực tiếp/gián tiếp, kiểm soát, bị kiểm soát hoặc cùng chịu kiểm soát; cả công ty con cũng là Affiliate.
- `F:BE/OwnershipAndControl/CorporateControl/isAffiliateOf`: cha = []; domain = F:BE/OwnershipAndControl/CorporateControl/Affiliate; range = F:BE/OwnershipAndControl/CorporateControl/Affiliate. Quan hệ đối xứng, rộng hơn associate_of.
- `F:BE/OwnershipAndControl/CorporateControl/hasAffiliate`: cha = ['F:FND/OwnershipAndControl/Control/isControlledPartyOf']; domain = C:Organizations/LegalEntity; range = F:BE/OwnershipAndControl/CorporateControl/Affiliate. Chiều công ty → bên liên quan; rộng.
- `F:BE/OwnershipAndControl/CorporateControl/SignificantShareholder`: cha = ['F:BE/OwnershipAndControl/CorporateControl/VotingShareholder']; domain = -; range = -. Cổ đông sở hữu quyền biểu quyết đáng kể dưới 50% nhưng trên một ngưỡng; gần với liên kết theo tỷ lệ nhưng ở phía bên nắm cổ phần, không phải công ty được đầu tư.
- `F:BE/LegalEntities/FormalBusinessOrganizations/JointVenture`: cha = ['C:Organizations/LegalEntity']; domain = -; range = -. Lớp thực thể pháp lý liên doanh: là loại thực thể, hẹp hơn associate_of (ta gộp liên kết và liên doanh).
- `F:BE/OwnershipAndControl/CorporateControl/JointVenturePartner`: cha = ['F:BE/OwnershipAndControl/ControlParties/EntityControllingParty']; domain = -; range = -. Vai trò bên góp vốn liên doanh; không phải quan hệ.

Không tìm thấy: Associate; hasAssociate; isAssociateOf; SignificantInfluence

## F07: Kiểm soát (trực tiếp hoặc gián tiếp)

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:FND/OwnershipAndControl/Control/Control` | class | close | không | Release | situation in which some party has the power to direct or strongly influence the direction of the management and policies related to something |
| `F:FND/Relations/Relations/controls` | object_property | close | không | Release | exercises authority or influence over |
| `F:FND/Relations/Relations/isControlledBy` | object_property | close | không | Release | is influenced, managed, or directed by |
| `F:FND/OwnershipAndControl/Control/ControllingParty` | class | related | có | Release | actor that exercises some form of control in the context of some situation |
| `F:BE/OwnershipAndControl/ControlParties/MajorityControllingParty` | class | related | có | Release | controlling party that possesses, either directly or indirectly, the power to direct or cause the direction of the management and policies of a legal person, whether through the ownership of a majority of voting securities, by contract, or otherwise |
| `F:BE/OwnershipAndControl/ControlParties/EntityControllingParty` | class | related | có | Release | party that has the authority to control some legal entity |
| `F:FND/OwnershipAndControl/Control/DeFactoControl` | class | narrower | không | Release | control that exists informally and is accepted, although not formally recognized |
| `F:FND/OwnershipAndControl/Control/DeJureControl` | class | narrower | không | Release | control that exists as a matter of law, i.e., legitimate, legal control of something |
| `F:BE/OwnershipAndControl/ControlParties/InfluenceBasedDeFactoControl` | class | narrower | không | Release | informal control that involves influence over some party |
| `F:BE/OwnershipAndControl/ControlParties/ContractualControl` | class | narrower | không | Release | control established through the terms of some contract |
| `F:BE/OwnershipAndControl/CorporateControl/isControllingAffiliateOf` | object_property | narrower | không | Release | controls directly, or indirectly through one or more intermediaries |
| `F:BE/OwnershipAndControl/CorporateControl/hasControllingAffiliate` | object_property | narrower | không | Release | is directly, or indirectly through one or more intermediaries, controlled by |
| `F:FND/OwnershipAndControl/OwnershipAndControl/ownsAndControls` | object_property | narrower | không | Release | directs and exercises authoritative or dominating influence over some thing that is also owned |

- `F:FND/OwnershipAndControl/Control/Control`: cha = ['C:PartiesAndSituations/Situation']; domain = -; range = -. Tình huống Control (n-ary): 'party has the power to direct or strongly influence the direction of the management and policies'; note nêu kiểm soát trực tiếp hoặc gián tiếp, qua cổ phần hoặc hợp đồng. Tình huống, không phải quan hệ hai ngôi.
- `F:FND/Relations/Relations/controls`: cha = ['C:PartiesAndSituations/playsActiveRoleThatDirectlyAffects']; domain = C:PartiesAndSituations/Party; range = -. Thuộc tính hai ngôi 'controls' (exercises authority or influence over) khớp quan hệ controls của ta; domain Party.
- `F:FND/Relations/Relations/isControlledBy`: cha = ['C:PartiesAndSituations/experiencesDirectly']; domain = -; range = C:PartiesAndSituations/Party. Nghịch đảo của controls.
- `F:FND/OwnershipAndControl/Control/ControllingParty`: cha = ['C:PartiesAndSituations/Actor']; domain = -; range = -. Vai trò bên kiểm soát trong tình huống Control.
- `F:BE/OwnershipAndControl/ControlParties/MajorityControllingParty`: cha = ['F:BE/OwnershipAndControl/ControlParties/EntityControllingParty']; domain = -; range = -. Bên kiểm soát đa số quyền biểu quyết hoặc hợp đồng 'or otherwise' (vai trò).
- `F:BE/OwnershipAndControl/ControlParties/EntityControllingParty`: cha = ['F:FND/OwnershipAndControl/Control/ControllingParty']; domain = -; range = -. Bên có quyền kiểm soát một thực thể pháp lý (vai trò).
- `F:FND/OwnershipAndControl/Control/DeFactoControl`: cha = ['F:FND/OwnershipAndControl/Control/Control']; domain = -; range = -. Kiểm soát thực tế không chính thức; note nêu ngưỡng 50% biểu quyết.
- `F:FND/OwnershipAndControl/Control/DeJureControl`: cha = ['F:FND/OwnershipAndControl/Control/Control', 'F:FND/Law/LegalCapacity/LegalConstruct']; domain = -; range = -. Kiểm soát theo luật.
- `F:BE/OwnershipAndControl/ControlParties/InfluenceBasedDeFactoControl`: cha = ['F:FND/OwnershipAndControl/Control/DeFactoControl']; domain = -; range = -. Kiểm soát thực tế dựa trên ảnh hưởng.
- `F:BE/OwnershipAndControl/ControlParties/ContractualControl`: cha = ['F:FND/OwnershipAndControl/Control/DeJureControl']; domain = -; range = -. Kiểm soát qua hợp đồng.
- `F:BE/OwnershipAndControl/CorporateControl/isControllingAffiliateOf`: cha = ['F:BE/OwnershipAndControl/CorporateControl/isAffiliateOf', 'C:PartiesAndSituations/actsOn']; domain = F:BE/OwnershipAndControl/CorporateControl/ControllingAffiliate; range = F:BE/OwnershipAndControl/CorporateControl/ControlledAffiliate. Kiểm soát trực tiếp hoặc gián tiếp qua trung gian, giữa các Affiliate; gần nhất với controls bắc cầu của ta.
- `F:BE/OwnershipAndControl/CorporateControl/hasControllingAffiliate`: cha = ['C:PartiesAndSituations/isAffectedBy', 'F:BE/OwnershipAndControl/CorporateControl/isAffiliateOf']; domain = F:BE/OwnershipAndControl/CorporateControl/ControlledAffiliate; range = F:BE/OwnershipAndControl/CorporateControl/ControllingAffiliate. Nghịch đảo của isControllingAffiliateOf.
- `F:FND/OwnershipAndControl/OwnershipAndControl/ownsAndControls`: cha = ['F:FND/Relations/Relations/controls', 'F:FND/OwnershipAndControl/Ownership/owns']; domain = C:PartiesAndSituations/Party; range = -. Vừa sở hữu vừa kiểm soát; hẹp hơn controls.

Không tìm thấy: isUnderControlOf; hasControl (thuộc tính riêng)

Ghi chú nguyên văn (explanatoryNote / skos:note):
- `F:FND/OwnershipAndControl/Control/Control`: Control may be direct (explicit) or indirect (implicit), derived through ownership of voting shares, beneficial ownership, other ownership relations, through provisions of a contract, or otherwise.
- `F:FND/OwnershipAndControl/Control/DeFactoControl`: For example, de facto acquisition or change of control means the acquisition, directly or indirectly, by any person or group of persons acting jointly or in concert, of beneficial ownership of, or control or direction over, sufficient voting shares of some legal entity to permit such person or persons to exercise, or to control or direct the voting of, 50 percent or more of the total number of votes in that entity.

## F08: Nhóm công ty / tập đoàn; công ty mẹ cao nhất

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/OwnershipAndControl/CorporateControl/GlobalUltimateParent` | class | close | có | Release | party that is recognized as the ultimate parent of a given organization world-wide |
| `F:BE/OwnershipAndControl/CorporateControl/hasGlobalUltimateParent` | object_property | close | không | Release | relates an organization to another recognized as its ultimate parent, if it has one |
| `F:BE/OwnershipAndControl/CorporateControl/DomesticUltimateParent` | class | related | có | Release | party that is recognized as the ultimate parent of a given organization within the country or jurisdiction of incorporation or organization |
| `F:BE/OwnershipAndControl/CorporateControl/hasDomesticUltimateParent` | object_property | related | không | Release | relates an organization to another recognized as its ultimate parent, within its country or jurisdiction of incorporation, if it has one |
| `F:BE/OwnershipAndControl/CorporateControl/TotalControllingInterestParty` | class | narrower | có | Release | voting shareholder that owns 100 percent of the voting shares in some legal entity |
| `F:BE/LegalEntities/LEIEntities/isUltimatelyConsolidatedBy` | object_property | related | không | Release | indicates that the entity considered the 'end node' or consolidating entity (parent) fully consolidates the accounting of the 'start node' (child) per the accounting rules specified, and is the most distant consolidating entity to that child in any applicable ownership hierarchy |
| `F:FND/Organizations/FormalOrganizations/Group` | class | related | không | Release | collection of agents (people, organizations, software agents, etc.) that are considered as a unit |

- `F:BE/OwnershipAndControl/CorporateControl/GlobalUltimateParent`: cha = ['F:BE/OwnershipAndControl/CorporateControl/TotalControllingInterestParty']; domain = -; range = -. Bên được công nhận là công ty mẹ tối cao toàn cầu; vai trò, con của TotalControllingInterestParty.
- `F:BE/OwnershipAndControl/CorporateControl/hasGlobalUltimateParent`: cha = ['F:BE/OwnershipAndControl/ControlParties/hasMajorityControllingParty']; domain = -; range = F:BE/OwnershipAndControl/CorporateControl/GlobalUltimateParent. Quan hệ tổ chức → mẹ tối cao; gần nhất với in_group_top (công ty đứng đầu chuỗi kiểm soát).
- `F:BE/OwnershipAndControl/CorporateControl/DomesticUltimateParent`: cha = ['F:BE/OwnershipAndControl/CorporateControl/TotalControllingInterestParty']; domain = -; range = -. Mẹ tối cao trong cùng quốc gia; ta chỉ có một nước.
- `F:BE/OwnershipAndControl/CorporateControl/hasDomesticUltimateParent`: cha = ['F:BE/OwnershipAndControl/ControlParties/hasMajorityControllingParty']; domain = -; range = F:BE/OwnershipAndControl/CorporateControl/DomesticUltimateParent. Quan hệ tương ứng.
- `F:BE/OwnershipAndControl/CorporateControl/TotalControllingInterestParty`: cha = ['F:BE/OwnershipAndControl/CorporateControl/SignificantShareholder', 'F:BE/OwnershipAndControl/ControlParties/TotalOwner']; domain = -; range = -. Cổ đông nắm 100% quyền biểu quyết (synonym 'parent company'); hẹp, khác chuỗi kiểm soát nhiều tầng.
- `F:BE/LegalEntities/LEIEntities/isUltimatelyConsolidatedBy`: cha = ['F:BE/LegalEntities/LEIEntities/isConsolidatedBy']; domain = -; range = C:Organizations/LegalEntity. Thực thể hợp nhất kế toán xa nhất trong phân cấp sở hữu (góc nhìn ISO 17442/LEI); gần với 'đứng đầu chuỗi' nhưng dựa trên hợp nhất kế toán, không phải kiểm soát.
- `F:FND/Organizations/FormalOrganizations/Group`: cha = ['C:Collections/Collection']; domain = -; range = -. Lớp Group chỉ là 'collection of agents ... considered as a unit' (con của Collection), không phải tập đoàn công ty có mẹ.

Không tìm thấy: CorporateGroup; BusinessGroup; UltimateParent (lớp chung); hasUltimateParent; hasDirectParent; ParentCompany (chỉ là synonym của TotalControllingInterestParty)

## F09: Trụ sở chính ở một tỉnh; quan hệ 'có trụ sở tại'

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `C:Organizations/isDomiciledIn` | object_property | close | không | not_declared | indicates the principal place where an entity conducts business within some country, such as where its headquarters is located |
| `F:BE/LegalEntities/FormalBusinessOrganizations/hasHeadquartersAddress` | object_property | related | không | Release | indicates the main address at which communications may be delivered for the organization |
| `F:BE/LegalEntities/FormalBusinessOrganizations/hasRegisteredAddress` | object_property | related | không | Release | identifies an address that is officially recorded with some government authority and at which legal papers may be served |
| `F:BE/LegalEntities/LEIEntities/hasLegalAddress` | object_property | related | không | Release | indicates the legal address for the entity, in the jurisdiction in which the entity is established, used for registration purposes with respect to obtaining an LEI |

- `C:Organizations/isDomiciledIn`: cha = ['C:Locations/hasRegion']; domain = C:Organizations/FormalOrganization; range = C:Locations/GeopoliticalEntity. Nối FormalOrganization với GeopoliticalEntity; định nghĩa nêu 'principal place where an entity conducts business ... such as where its headquarters is located'; gần nhất với headquartered_in (tỉnh).
- `F:BE/LegalEntities/FormalBusinessOrganizations/hasHeadquartersAddress`: cha = ['F:BE/LegalEntities/FormalBusinessOrganizations/hasOperatingAddress']; domain = -; range = F:FND/Places/Addresses/PhysicalAddress. Nối tổ chức với PhysicalAddress (địa chỉ), không phải đơn vị hành chính; nếu cần mô hình địa chỉ.
- `F:BE/LegalEntities/FormalBusinessOrganizations/hasRegisteredAddress`: cha = ['F:FND/Places/Addresses/hasAddress']; domain = C:PartiesAndSituations/Party; range = F:FND/Places/Addresses/ConventionalStreetAddress. Địa chỉ đăng ký pháp lý, khác trụ sở hoạt động.
- `F:BE/LegalEntities/LEIEntities/hasLegalAddress`: cha = ['F:BE/LegalEntities/FormalBusinessOrganizations/hasRegisteredAddress']; domain = C:Organizations/LegalEntity; range = F:FND/Places/Addresses/ConventionalStreetAddress. Địa chỉ pháp lý theo LEI; không phải tỉnh.

Không tìm thấy: hasHeadquarters (không có thuộc tính đến vùng); Headquarters (lớp)

## F10: Tỉnh, thành phố (đơn vị hành chính cấp một)

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `C:Locations/CountrySubdivision` | class | close | không | not_declared | geopolitical entity that is a legal division of a country, dependency, or other area of special geopolitical interest related to a country or other geopolitical entity |
| `L:Countries/CountryRepresentation/CountrySubdivision` | class | close | không | not_declared | a geopolitical entity, typically a division of a country, dependency, or other area of special geopolitical interest related to a country or other geopolitical entity |
| `C:Locations/GeopoliticalEntity` | class | broader | không | not_declared | geographic area that represents a geophysical location associated with some form of political structure |

- `C:Locations/CountrySubdivision`: cha = ['C:Locations/GeopoliticalEntity']; domain = -; range = -. 'geopolitical entity that is a legal division of a country'; hasPrimarySubdivision nói rõ 'state or province'. Không có lớp riêng cho cấp một; CountrySubdivision rộng hơn (mọi cấp).
- `L:Countries/CountryRepresentation/CountrySubdivision`: cha = ['L:Countries/CountryRepresentation/GeopoliticalEntity']; domain = -; range = -. Lớp tương ứng trong LCC (mã ISO 3166-2), ontology mà FIBO nhập.
- `C:Locations/GeopoliticalEntity`: cha = ['C:Locations/GeographicRegion']; domain = -; range = -. Lớp cha của CountrySubdivision.

Không tìm thấy: Province; FederatedSovereignty (không có lớp riêng cho cấp một; hasPrimarySubdivision chỉ là thuộc tính con của hasSubdivision)

## F11: Tỷ lệ sở hữu, tỷ lệ quyền biểu quyết (thuộc tính của quan hệ sở hữu)

| IRI | loại | khớp | vai trò | maturity | định nghĩa (nguyên văn) |
|---|---|---|---|---|---|
| `F:BE/LegalEntities/LEIEntities/hasOwnershipPercentage` | datatype_property | close | không | Release | the percentage ownership interest in the owned entity owned by owning entity, if known |
| `F:BE/OwnershipAndControl/OwnershipParties/EntityOwnership` | class | related | không | Release | ownership by some party of an interest in some non-governmental formal organization |
| `F:BE/OwnershipAndControl/OwnershipParties/hasOwningEntity` | object_property | related | không | Release | indicates a party that owns a formal organization |
| `F:BE/OwnershipAndControl/OwnershipParties/hasOwnedEntity` | object_property | related | không | Release | indicates a formal organization, including potentially a sole proprietorship, that is owned by a legal person |
| `F:BE/OwnershipAndControl/CorporateControl/VotingShareholder` | class | related | có | Release | shareholder whose shares confer the right to vote in corporate elections, including the right to elect directors at annual or special meetings, and to express their views to corporate management and directors on significant issues that may affect the value of those shares |
| `F:FND/Accounting/CurrencyAmount/PercentageMonetaryAmount` | class | related | không | Release | measure of some amount of money expressed as a percentage of some other amount, some notional amount or some concrete money amount |

- `F:BE/LegalEntities/LEIEntities/hasOwnershipPercentage`: cha = ['F:BE/LegalEntities/LEIEntities/isQuantifiedBy']; domain = -; range = http://www.w3.org/2001/XMLSchema#decimal. Thuộc tính dữ liệu xsd:decimal 'percentage ownership interest in the owned entity owned by owning entity'; không khai domain; khớp tỷ lệ sở hữu.
- `F:BE/OwnershipAndControl/OwnershipParties/EntityOwnership`: cha = ['F:FND/OwnershipAndControl/Ownership/Ownership']; domain = -; range = -. Tình huống sở hữu (n-ary) giữa bên sở hữu và tổ chức được sở hữu; chỗ để gắn tỷ lệ.
- `F:BE/OwnershipAndControl/OwnershipParties/hasOwningEntity`: cha = ['C:PartiesAndSituations/hasActiveParty']; domain = F:BE/OwnershipAndControl/OwnershipParties/EntityOwnership; range = C:Organizations/LegalPerson. Nối EntityOwnership với bên sở hữu.
- `F:BE/OwnershipAndControl/OwnershipParties/hasOwnedEntity`: cha = ['C:PartiesAndSituations/isExperiencedBy']; domain = F:BE/OwnershipAndControl/OwnershipParties/EntityOwnership; range = _bnode. Nối EntityOwnership với thực thể bị sở hữu.
- `F:BE/OwnershipAndControl/CorporateControl/VotingShareholder`: cha = ['F:BE/OwnershipAndControl/CorporateOwnership/Shareholder', 'F:BE/OwnershipAndControl/ControlParties/DeJureControllingInterestParty']; domain = -; range = -. Vai trò cổ đông có quyền biểu quyết; FIBO không có thuộc tính tỷ lệ quyền biểu quyết.
- `F:FND/Accounting/CurrencyAmount/PercentageMonetaryAmount`: cha = ['C:QuantitiesAndUnits/Percentage']; domain = -; range = -. Phần trăm của một số tiền, không phải tỷ lệ sở hữu; ghi để loại.

Không tìm thấy: hasPercentageOwnership; PercentageOwnership; hasVotingRights; hasVotingPercentage (không có thuộc tính tỷ lệ quyền biểu quyết)

## Tệp đã tải

Tổng: 59 tệp RDF/XML (FIBO thẻ master_2026Q3: 49; OMG Commons: 9; LCC: 1).

| đường dẫn | sha256 |
|---|---|
| `data/external/fibo/master_2026Q3/BE/Corporations/Corporations.rdf` | `9d0dd0cd6fb33cc59011891b96cb400d370515ff04464f69e1c8777dac5fd257` |
| `data/external/fibo/master_2026Q3/BE/Corporations/MetadataBECorporations.rdf` | `1e0a364748ada8b2c57c94ac9b7ed1add8371f29a17dc4d8d4d3bd665a84d89f` |
| `data/external/fibo/master_2026Q3/BE/FunctionalEntities/FunctionalEntities.rdf` | `dd49654a5435f499633f693f0974b563edc52fc3e0a8e53ad133c0e1a058f4b2` |
| `data/external/fibo/master_2026Q3/BE/FunctionalEntities/MetadataBEFunctionalEntities.rdf` | `5dc8584b809a655b4a2735055399f23b3cafafefdec43b090281073e068a2fa7` |
| `data/external/fibo/master_2026Q3/BE/FunctionalEntities/Publishers.rdf` | `52dc4fa3121b945675a09d16cf2ac667857ea974e3e8d588be8576218b9a93d6` |
| `data/external/fibo/master_2026Q3/BE/LegalEntities/CorporateBodies.rdf` | `13bcc4c012154230cd00f775c3ec12f4cf29616e7c484f2b2b9f61f659dd3235` |
| `data/external/fibo/master_2026Q3/BE/LegalEntities/FormalBusinessOrganizations.rdf` | `60686e1934350885e2c1fdd78a99e7d9ad6ca49f3f4ea0b15b52e185028d6f7b` |
| `data/external/fibo/master_2026Q3/BE/LegalEntities/LegalPersons.rdf` | `d55897f004e97c7ad355ca8800641805f3836338a1c9cdb58614c7b5ef5eb101` |
| `data/external/fibo/master_2026Q3/BE/LegalEntities/LEIEntities.rdf` | `6a24df8bfa2923512cdde5c48c725b9ab505a6d1fe0082d29c97071adf61e29e` |
| `data/external/fibo/master_2026Q3/BE/LegalEntities/MetadataBELegalEntities.rdf` | `dccb56a118a2ac79819680b64ce16c46d79c4deada085dcbc700c166b724f1c6` |
| `data/external/fibo/master_2026Q3/BE/OwnershipAndControl/ControlParties.rdf` | `4f6951000cd1170174aa5e156e7febf2fed7fb0e4dc7e61ce2b0fec9a47f2c5f` |
| `data/external/fibo/master_2026Q3/BE/OwnershipAndControl/CorporateControl.rdf` | `8bef1195064a29e2a15322a2773afc815f0cfd170a0d821bd49a3687a8f0e120` |
| `data/external/fibo/master_2026Q3/BE/OwnershipAndControl/CorporateOwnership.rdf` | `caa7cd8e61645849921ba376344ef633c90bcebf3c8775689522b9b0a896cc83` |
| `data/external/fibo/master_2026Q3/BE/OwnershipAndControl/Executives.rdf` | `54bbad3e6efaab361333ac845c2ec394b7dc48590cad6f42a6a9425d72b6de28` |
| `data/external/fibo/master_2026Q3/BE/OwnershipAndControl/MetadataBEOwnershipAndControl.rdf` | `7af0eb041fe9e774a192ddc2a9c50eed2fe60cc22e074ae0646ab9db63070745` |
| `data/external/fibo/master_2026Q3/BE/OwnershipAndControl/OwnershipParties.rdf` | `05f6b0a9db27eee7ef7f4a56cb5a348b03d9bfa1b0fd72bec5b17815af3d39bf` |
| `data/external/fibo/master_2026Q3/BE/Partnerships/MetadataBEPartnerships.rdf` | `03e6a69b0d3b11751bdcb81e5bd6d0a47a8eb1bba32defb3e829602ba8a1df21` |
| `data/external/fibo/master_2026Q3/BE/Partnerships/Partnerships.rdf` | `fdca04ae8217b65cdcfccf96c87010c903e8667d9c102a8d632285375d71ad70` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/BusinessCenters.rdf` | `1d1d6450712a3c27901386d6a0cc3dc449b4f6fba74867389596e7b887464a49` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/BusinessCentersIndividuals.rdf` | `77bbbaa19551d05ff4765344447e3930d33655366ea25a2422b98360aa14d7a8` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/BusinessRegistries.rdf` | `6ae196f1b5b2f5ba8779a1dfacf0144409a5672ad0d85e4d2e47645f6a1df439` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/CommercialRegistrationAuthorities.rdf` | `9587a2821d4771ed8e7e2936a0a0f529edb6b85f68d80a347eb795fa5c1eff50` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/FinancialServicesEntities.rdf` | `f1047cce38f164b6f49bd6c21a340073f0168ff1b36a491e1556b79ad7d6d0da` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/InternationalRegistriesAndAuthorities.rdf` | `db39daef7befedaf5827f34ecebd87b38200755d47e0cf9725ac01fa88c528fe` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/Markets.rdf` | `c26937c21f4184f4d1658f552b1275860efad33674e8199d269661b8ffd2ffc4` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/MarketsIndividuals.rdf` | `1e0f4ecf142ba4aa3ef291b5ad3932d352c097d4afe344dbd26f9d5bfdf8a063` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/MetadataFBCFunctionalEntities.rdf` | `0ef22282c23e44943c9830da19d5379904fcaedcaa8abcf8e07b65f9aa184442` |
| `data/external/fibo/master_2026Q3/FBC/FunctionalEntities/RegulatoryAgencies.rdf` | `5036f185222c9c52a3baaebe9ce59f238c07dd02b5576703067509f07dacaafb` |
| `data/external/fibo/master_2026Q3/FND/Accounting/AccountingEquity.rdf` | `e61603ef59e1b353fdef960c04f6d081a4590d27aa28318c60c0dc640d9cdccf` |
| `data/external/fibo/master_2026Q3/FND/Accounting/CashFlows.rdf` | `3ce1b7e2334a77dbb87b79e81c49fb4def636c75188375e6c4887d03448ad4f7` |
| `data/external/fibo/master_2026Q3/FND/Accounting/CurrencyAmount.rdf` | `be01e537ca214a7f1fda1a4f8aeb23b854a002de547dbbc4b109b28e3e8c03d4` |
| `data/external/fibo/master_2026Q3/FND/Accounting/ISO4217-CurrencyCodes.rdf` | `8da7c4e1e175ca9628c3daa898eb77da9a98f85adb8e55a97c86b118606624e9` |
| `data/external/fibo/master_2026Q3/FND/Accounting/MetadataFNDAccounting.rdf` | `2bc0c57a77825eaaca0faae70d5713a51d7c10769974a55860f1c65385d84d05` |
| `data/external/fibo/master_2026Q3/FND/AgentsAndPeople/Agents.rdf` | `f40cfbf08c691cfb190e15afd3ebaccb7512df60ab8acbdf20d78232d8867b43` |
| `data/external/fibo/master_2026Q3/FND/AgentsAndPeople/MetadataFNDAgentsAndPeople.rdf` | `609753a27b9286d31c9e7165be88946db528e9ba3b0b3337f55c32734c9995f9` |
| `data/external/fibo/master_2026Q3/FND/AgentsAndPeople/People.rdf` | `de5483ee1328a44330c76aaa7c6cb70afe4ce56de39ae322a31da7fd878329bd` |
| `data/external/fibo/master_2026Q3/FND/Organizations/FormalOrganizations.rdf` | `096aa689714365c74308e35f71e0e1ccf8696e807fcee62885a568e6b018f961` |
| `data/external/fibo/master_2026Q3/FND/Organizations/MetadataFNDOrganizations.rdf` | `d56437154a6c90071ae7ee455f864aaf252dafa8c17ede1a0bbde678a5305a96` |
| `data/external/fibo/master_2026Q3/FND/OwnershipAndControl/Control.rdf` | `c96d1a23c9db41103a87c762a65ceca6704816db9136500cb87ced8f69d7b14e` |
| `data/external/fibo/master_2026Q3/FND/OwnershipAndControl/MetadataFNDOwnershipAndControl.rdf` | `aba8e1b82984e4e211409ad4a6ad8a9f664af89641083f173bf9af3441c098b9` |
| `data/external/fibo/master_2026Q3/FND/OwnershipAndControl/Ownership.rdf` | `52a60e23377e440160c33d9a7ab2f24a882ceec879ac0a3fed331e738baff43e` |
| `data/external/fibo/master_2026Q3/FND/OwnershipAndControl/OwnershipAndControl.rdf` | `85154189ed11e4ee44303c4b2b28a0ba855086e2e326d7c831689dbd9680abd5` |
| `data/external/fibo/master_2026Q3/FND/Places/Addresses.rdf` | `803e78d7595ae5032c53d66f9c381f1385d50690b849ada4714e5b0c1836543c` |
| `data/external/fibo/master_2026Q3/FND/Places/Facilities.rdf` | `13acf962d2d9bbc5c790dd123fafdcdea6fb151779d29a2cad054267cce422ab` |
| `data/external/fibo/master_2026Q3/FND/Places/MetadataFNDPlaces.rdf` | `bf96cfea680edf9ea662ece2ec6fcce31dd3f1bc858ee701fdcd4bfee40a9afe` |
| `data/external/fibo/master_2026Q3/FND/Places/RealProperty.rdf` | `ca19736b2ce96a4bfbe3de6d540e0d1816b484941dc0f0ddecf44037b217446a` |
| `data/external/fibo/master_2026Q3/FND/Places/VirtualPlaces.rdf` | `438392ab8ef9dce6a82f22719521b06cd6aaa6c8e0e4266cf15f5e4f6428a79c` |
| `data/external/fibo/master_2026Q3/FND/Relations/MetadataFNDRelations.rdf` | `d37882e758cdb30e66eecbd506d24a77ff9985ae2b6ab6aa2069a81488f2cb4f` |
| `data/external/fibo/master_2026Q3/FND/Relations/Relations.rdf` | `e34a47bbf8c3d64aa2f747c14fd1f8871175eaea4a2720d1a347fb60837eaace` |
| `data/external/fibo/omg_commons/BusinessAuthorizations.rdf` | `603b9985b7553c49cd5e9adfd055dab8c4fb1b3d88a6db51e031d6df9cef12d3` |
| `data/external/fibo/omg_commons/Classifiers.rdf` | `766312bdb13a27cdc6fe722d5be3c815135a284dbb5e6990455cc655aecad6e9` |
| `data/external/fibo/omg_commons/Collections.rdf` | `44450edbe870cad6fa406319ecb21fed6a27824904e865b1d683f8bfd2a03553` |
| `data/external/fibo/omg_commons/ContextualDesignators.rdf` | `aa1c6c1d403a79b04b5f1cf65d1cd993b64d87aee51b9f7a3889ea06f01a96a8` |
| `data/external/fibo/omg_commons/Designators.rdf` | `6475c00a66050560c11560c91e824118aaa4f13f9e0d62e8eddaf2eb6a447eca` |
| `data/external/fibo/omg_commons/Locations.rdf` | `0d6a8eedb4461f4256ea61f03506e882bdadc8b1ca2024493eb6585b3e574c31` |
| `data/external/fibo/omg_commons/Organizations.rdf` | `3a1ab7e936b656fff8aa8beb44d30ddc02aaa6f6eac5353d4157e355ef164eb7` |
| `data/external/fibo/omg_commons/PartiesAndSituations.rdf` | `1c207e4f04e51fee7d06bbee1e5c53ae90f04374da3568e0470699d8f20cc1f3` |
| `data/external/fibo/omg_commons/RolesAndCompositions.rdf` | `81d40576c2afa3f1a9fabd0b08f67a31e1a82bead9467782d8450d7b331275fc` |
| `data/external/fibo/omg_lcc/CountryRepresentation.rdf` | `9f4cb2a7880e4d064adacd8edbf37a82d7e44016b964b60f1096f07c52584287` |

## URL không tải được

- `https://www.omg.org/spec/LCC/Languages/LanguageRepresentation/` (404, không cần)
- `https://www.omg.org/spec/LCC/Countries/Regions/` (404, thử đoán đường dẫn, không dùng)
- Không có URL nào của FIBO (GitHub) bị lỗi; mọi tệp liệt kê ở trên đều tải được.
